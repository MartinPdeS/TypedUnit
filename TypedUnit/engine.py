"""Numerical checks shared by direct and compiled validation."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import islice
import numpy as np
import pint
from . import constraints as c
from .exceptions import (
    ConstraintViolationError,
    DimensionalityError,
    PhysicalKindError,
    RegistryMismatchError,
    ShapeMismatchError,
)
from .shapes import Tensor
from .units import angle_order, ureg


@dataclass(frozen=True)
class Contract:
    """One leaf of a compiled annotation."""

    unit: type | None = None
    target: str | None = None
    shape: object = None
    checks: tuple = ()
    kind: str | None = None


@lru_cache(maxsize=256)
def target_angle(target):
    """Cache angular aliases for the package registry only."""
    return angle_order(ureg.Unit(target))


def convert(value, *, target, name, registry=None):
    """Return a converted quantity after registry and physical checks."""
    if not isinstance(value, pint.Quantity):
        raise DimensionalityError(
            f"requires an explicit quantity with units compatible with {target}.", name=name
        )
    if registry is not None and value._REGISTRY is not registry:
        raise RegistryMismatchError("must belong to the specified unit registry.", name=name)
    try:
        order = (
            target_angle(target)
            if value._REGISTRY is ureg
            else angle_order(value._REGISTRY.Unit(target))
        )
        if order and angle_order(value.units) != order:
            raise PhysicalKindError(
                f"requires explicit angular units compatible with {target}.", name=name
            )
        return value.to(target)
    except (pint.DimensionalityError, pint.UndefinedUnitError) as error:
        raise DimensionalityError(
            f"must have units compatible with {target}, got {value.units}.",
            name=name,
            expected=target,
            actual=str(value.units),
        ) from error


def check_values(array, *, contract, name, bindings, quantity):
    """Check shape and numerical constraints, recording named axes per call."""
    shape = contract.shape
    if shape is Tensor and not array.ndim:
        raise ShapeMismatchError("must have at least one axis.", name=name)
    if shape is not None and shape is not Tensor:
        if not shape.matches(array.shape):
            raise ShapeMismatchError(
                f"must have {shape}, got shape {array.shape}.",
                name=name,
                expected=shape.dimensions,
                actual=array.shape,
            )
        for axis, size in zip(shape.dimensions, array.shape):
            if isinstance(axis, str):
                length, source = bindings.setdefault(axis, (size, name))
                if size != length:
                    raise ShapeMismatchError(
                        f"has shape {array.shape}. Dimension {axis} is {size}, expected {length} from '{source}'.",
                        name=name,
                        axis=axis,
                        expected=length,
                        actual=size,
                        source=source,
                    )
    for rule in contract.checks:
        values = array
        if isinstance(rule, (c.Range, c.GreaterThan, c.LessThan)) and rule.unit is not None:
            values = np.asarray(convert(quantity, target=rule.unit, name=name).magnitude)
        if values.dtype.kind not in "iufc":
            raise ConstraintViolationError("must have numeric magnitudes.", name=name)
        if rule is c.Finite:
            valid, description = np.isfinite(values), "finite"
        elif rule is c.NonZero:
            valid, description = values != 0, "nonzero"
        elif rule is c.Float:
            valid, description = values.dtype.kind == "f", "real floating-point"
        elif rule is c.Float64:
            valid, description = values.dtype == np.float64, "float64"
        elif rule is c.Real:
            valid, description = values.dtype.kind != "c", "real"
        elif rule is c.Integer:
            valid, description = values.dtype.kind in "iu", "integer"
        elif rule is c.Complex:
            valid, description = values.dtype.kind == "c", "complex"
        elif rule is c.Contiguous:
            valid, description = values.flags.c_contiguous, "C-contiguous"
        elif rule is c.Writable:
            valid, description = values.flags.writeable, "writable"
        elif rule is c.Unique:
            valid, description = np.unique(values).size == values.size, "unique"
        elif values.dtype.kind == "c":
            raise ConstraintViolationError("must be real for ordered comparisons.", name=name)
        elif rule is c.Positive:
            valid, description = values > 0, "positive"
        elif rule is c.NonNegative:
            valid, description = values >= 0, "nonnegative"
        elif rule is c.Negative:
            valid, description = values < 0, "negative"
        elif isinstance(rule, c.Range):
            valid, description = (
                (values >= rule.minimum) & (values <= rule.maximum),
                f"in [{rule.minimum}, {rule.maximum}]",
            )
        elif isinstance(rule, c.LessThan):
            valid, description = values < rule.maximum, f"less than {rule.maximum}"
        elif isinstance(rule, c.GreaterThan):
            valid, description = values > rule.minimum, f"greater than {rule.minimum}"
        elif rule in (c.Increasing, c.Decreasing, c.UniformlySpaced, c.LogSpaced):
            if values.ndim != 1:
                raise ShapeMismatchError("requires a vector for ordering or spacing.", name=name)
            description = rule.__name__
            if rule is c.Increasing:
                valid = bool(np.all(values[1:] > values[:-1]))
            elif rule is c.Decreasing:
                valid = bool(np.all(values[1:] < values[:-1]))
            elif (
                values.size < 2
                or not np.isfinite(values).all()
                or (rule is c.LogSpaced and np.any(values <= 0))
            ):
                valid = False
            else:
                samples = values.astype(np.float64, copy=False)
                delta = np.diff(np.log(samples) if rule is c.LogSpaced else samples)
                valid = bool(
                    delta[0] != 0
                    and np.isfinite(delta).all()
                    and np.allclose(delta, delta[0], rtol=1e-6, atol=0)
                )
        else:
            valid, description = (values > 0) | (values < 0), "positive or negative"
        if not (valid if np.ndim(valid) == 0 else valid.all()):
            display_unit = getattr(rule, "unit", None) or (
                str(quantity.units) if quantity is not None else None
            )
            details = dict(
                shape=values.shape,
                dtype=str(values.dtype),
                constraint=description,
                unit=display_unit,
            )
            message = f"must be {description}. Received {values.dtype} {values.shape} {display_unit or ''}."
            if np.ndim(valid):
                indices = [
                    tuple(int(i) for i in np.unravel_index(index, values.shape))
                    for index in islice((i for i, ok in enumerate(valid.flat) if not ok), 3)
                ]
                details.update(
                    count=values.size - int(np.count_nonzero(valid)),
                    indices=indices,
                    values=[values[index].item() for index in indices],
                )
                message += f" {details['count']} invalid elements. Examples " + ", ".join(
                    f"{index} = {values[index]}" for index in indices
                )
            raise ConstraintViolationError(message, name=name, **details)
