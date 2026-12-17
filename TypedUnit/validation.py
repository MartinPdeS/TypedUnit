"""Direct validation of Pint quantities without modifying their values."""

# ruff: noqa: I001
from __future__ import annotations
import numpy as np
from pint import Quantity, UnitRegistry
from .constraints import Finite, Positive, NonNegative
from .engine import Contract, check_values, convert
from .exceptions import ConstraintViolationError
from .shapes import ShapeSpec


def validate_quantity(
    value: Quantity,
    *,
    unit: str,
    name: str,
    registry: UnitRegistry | None = None,
    shape: tuple[int | None, ...] | None = None,
    scalar: bool | None = None,
    positive: bool = False,
    nonnegative: bool = False,
    finite: bool = True,
) -> None:
    """Validate a quantity's registry, dimensions, shape, and magnitudes.

    Parameters
    ----------
    value : pint.Quantity
        Quantity to validate; it is not changed or replaced.
    unit : str
        Unit compatible with the required dimensionality. Magnitudes are
        checked after conversion to this unit.
    name : str
        Parameter name included in error messages.
    registry : pint.UnitRegistry or None, optional
        If supplied, require a quantity created by this exact registry. None
        accepts quantities from any Pint registry. Default is None.
    shape : tuple of int or None, optional
        Required magnitude shape. An empty tuple requires a scalar; None leaves
        the shape unrestricted. Default is None.
    scalar : bool or None, optional
        Compatibility shorthand for ``shape=()`` when true. False leaves the
        shape unrestricted. Do not combine with a non-None ``shape``.
    positive : bool, optional
        Require every magnitude to be strictly positive. Default is False.
    nonnegative : bool, optional
        Require every magnitude to be nonnegative. Default is False.
    finite : bool, optional
        Require finite magnitudes. Default is True. Set False only when the
        calling API deliberately permits non-finite sentinel values and checks
        them separately.

    Returns
    -------
    None
        The supplied quantity is preserved and no converted value is returned.

    Raises
    ------
    ValueError
        If value is not a Pint quantity, belongs to a disallowed registry, has
        incompatible units, or violates shape or sign requirements.
        If magnitudes are nonfinite or violate shape or sign requirements.
    """
    to_magnitude(
        value,
        unit=unit,
        name=name,
        registry=registry,
        shape=shape,
        scalar=scalar,
        positive=positive,
        nonnegative=nonnegative,
        finite=finite,
    )


def to_magnitude(
    value: Quantity,
    *,
    unit: str,
    name: str,
    registry: UnitRegistry | None = None,
    shape: tuple[int | None, ...] | None = None,
    scalar: bool | None = None,
    positive: bool = False,
    nonnegative: bool = False,
    finite: bool = True,
    dtype=None,
) -> np.ndarray:
    """Convert once and check numerical kernel inputs.

    Parameters
    ----------
    value : Quantity
        Source quantity. Its storage may be shared if no conversion is needed.
    unit, name : str
        Output unit and diagnostic parameter name.
    registry, shape, scalar, positive, nonnegative, finite : optional
        Same checks as validate_quantity. None in a shape matches any length.
    dtype : numpy dtype, optional
        Numeric output dtype. Complex-to-real and float-to-integer casts fail.

    Returns
    -------
    numpy.ndarray
        Converted magnitudes, zero-dimensional for scalar input.
    """
    if scalar is not None:
        if shape is not None:
            raise ValueError("Supply shape or scalar, not both.")
        shape = () if scalar else None
    quantity = convert(value, target=unit, name=name, registry=registry)
    array = np.asarray(quantity.magnitude)
    checks = tuple(
        rule
        for rule, enabled in ((Finite, finite), (Positive, positive), (NonNegative, nonnegative))
        if enabled
    )
    contract = Contract(shape=ShapeSpec(shape) if shape is not None else None, checks=checks)
    check_values(array, contract=contract, name=name, bindings={}, quantity=quantity)
    if dtype is not None and array.dtype != np.dtype(dtype):
        target = np.dtype(dtype)
        if (
            target.kind not in "iufc"
            or not np.can_cast(array.dtype, target, casting="same_kind")
            or (target.kind in "iu" and not np.can_cast(array.dtype, target))
        ):
            raise ConstraintViolationError(f"cannot convert {array.dtype} to {target}.", name=name)
        with np.errstate(over="ignore", under="ignore"):
            array = array.astype(target)
        check_values(array, contract=contract, name=name, bindings={}, quantity=quantity)
    return array
