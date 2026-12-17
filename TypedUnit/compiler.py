"""Compile Python hints into immutable validation plans."""

from dataclasses import dataclass
from types import UnionType
from typing import Annotated, Union, get_args, get_origin
import numpy as np
from pint import Quantity
from . import constraints as c
from .engine import Contract, check_values, convert
from .exceptions import (
    AnnotationError,
    ConstraintViolationError,
    DimensionalityError,
    PhysicalKindError,
    TypedUnitError,
)
from .shapes import Matrix, Scalar, ShapeSpec, Tensor, Vector
from .units import BaseUnit, NoUnit, Angle, SolidAngle, Probability

SHAPES = {
    Scalar: ShapeSpec(()),
    Vector: ShapeSpec((None,)),
    Matrix: ShapeSpec((None, None)),
    Tensor: Tensor,
}


@dataclass(frozen=True)
class Plan:
    """A quantity contract, union or homogeneous container."""

    contract: Contract | None = None
    children: tuple = ()
    container: type | None = None
    optional: bool = False
    plain: type | None = None

    def apply(self, value, *, name, bindings, normalize=False):
        """Check one argument or result, isolating speculative union bindings."""
        if value is None and self.optional:
            return None
        if self.plain:
            if isinstance(value, Quantity) or not isinstance(value, self.plain):
                raise ConstraintViolationError(f"requires a bare {self.plain.__name__}.", name=name)
            return value
        if self.container:
            if not isinstance(value, self.container):
                raise ConstraintViolationError(f"must be a {self.container.__name__}.", name=name)
            items = [
                self.children[0].apply(
                    item, name=f"{name}[{index}]", bindings=bindings, normalize=normalize
                )
                for index, item in enumerate(value)
            ]
            return self.container(items) if normalize else value
        if self.children:
            failures = []
            for child in self.children:
                trial = bindings.copy()
                try:
                    result = child.apply(value, name=name, bindings=trial, normalize=normalize)
                except TypedUnitError as error:
                    failures.append(error)
                    continue
                bindings.update(trial)
                return result
            if len(failures) == 1:
                raise failures[0]
            raise DimensionalityError(
                "must have units compatible with one alternative. "
                + " | ".join(map(str, failures)),
                name=name,
                alternatives=failures,
            )
        spec = self.contract
        quantity = None
        if spec.unit is NoUnit:
            if isinstance(value, Quantity):
                raise DimensionalityError("must not have units.", name=name)
            array = np.asarray(value)
            if array.dtype.kind not in "iufc":
                raise ConstraintViolationError("must be a bare numeric value.", name=name)
        else:
            try:
                spec.unit.check(value)
            except AssertionError as cause:
                exception_type = (
                    PhysicalKindError
                    if spec.unit in (Angle, SolidAngle, Probability)
                    else DimensionalityError
                )
                raise exception_type(
                    f"must have units compatible with {spec.unit.__name__}, got {getattr(value, 'units', type(value).__name__)}.",
                    name=name,
                    expected=spec.unit.__name__,
                ) from cause
            if spec.kind and getattr(value, "_typedunit_kind", None) != spec.kind:
                raise PhysicalKindError(
                    f"requires kind {spec.kind}.", name=name, expected=spec.kind
                )
            if spec.target is None and spec.shape is None and not spec.checks:
                return value
            quantity = (
                convert(value, target=spec.target, name=name) if spec.target is not None else value
            )
            magnitude = quantity.magnitude
            # A shape-only scalar contract needs no array allocation.
            if (
                not normalize
                and not spec.checks
                and spec.shape == SHAPES[Scalar]
                and np.isscalar(magnitude)
            ):
                return value
            array = np.asarray(magnitude)
        check_values(array, contract=spec, name=name, bindings=bindings, quantity=quantity)
        if normalize and spec.target is not None:
            return array[()] if not array.ndim else array
        return value


def compile_hint(hint, *, markers=()):
    """Build a plan once. Ignore annotations unrelated to TypedUnit."""
    origin, args = get_origin(hint), get_args(hint)
    if origin is Annotated:
        return compile_hint(args[0], markers=markers + args[1:])
    if origin in (Union, UnionType, list, tuple):
        children = tuple(
            compile_hint(arg, markers=markers)
            for arg in args
            if arg is not type(None) and arg is not Ellipsis
        )
        if not any(children):
            return None
        if origin in (Union, UnionType):
            alternatives = [arg for arg in args if arg is not type(None)]
            children = tuple(
                Plan(plain=arg)
                if child is None and arg in (float, int, complex, str, bool, np.ndarray)
                else child
                for arg, child in zip(alternatives, children)
            )
        if not all(children) or (origin in (list, tuple) and len(children) != 1):
            raise AnnotationError(f"Unsupported mixed TypedUnit annotation {hint}")
        return Plan(
            children=children,
            container=origin if origin in (list, tuple) else None,
            optional=type(None) in args and origin in (Union, UnionType),
        )
    if hint is not NoUnit and not (isinstance(hint, type) and issubclass(hint, BaseUnit)):
        if any(compile_hint(arg) for arg in args if arg is not hint):
            raise AnnotationError(f"Unsupported TypedUnit container {hint}")
        return None
    shape = target = kind = None
    checks = []
    for marker in markers:
        if isinstance(marker, ShapeSpec) or (isinstance(marker, type) and marker in SHAPES):
            if shape is not None:
                raise AnnotationError("A unit annotation can contain only one shape marker.")
            shape = SHAPES.get(marker, marker)
        elif isinstance(marker, c.To):
            if target is not None or hint is NoUnit:
                raise AnnotationError("Expected a single conversion unit on a quantity.")
            target = marker.unit
        elif isinstance(marker, c.Kind):
            if kind or not marker.label or hint is NoUnit:
                raise AnnotationError("Expected one nonempty kind on a quantity.")
            kind = marker.label
        elif (
            marker in c.MARKERS
            or isinstance(marker, c.OPTIONS)
            or (
                get_origin(marker) in (Union, UnionType)
                and set(get_args(marker)) == {c.Positive, c.Negative}
            )
        ):
            checks.append(marker)
    return Plan(contract=Contract(hint, target, shape, tuple(checks), kind))
