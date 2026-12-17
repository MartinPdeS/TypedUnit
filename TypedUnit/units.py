"""Physical quantity types and dimensional algebra."""

from copy import copy
import numpy as np
from functools import lru_cache
from types import UnionType
from typing import Annotated, Any, Union, get_args, get_origin
from pint import Quantity, UnitRegistry
from pint.util import UnitsContainer
from .constraints import MARKERS, OPTIONS, Finite, Float, Negative, NonZero, Positive
from .registry import ureg
from .shapes import Matrix, Scalar, ShapeSpec, Tensor, Vector


def tag_kind(value: Quantity, *, label: str) -> Quantity:
    """Label a shallow quantity copy. Reapply the label after arithmetic."""
    if not isinstance(value, Quantity) or not label:
        raise ValueError("A quantity and nonempty label are required")
    result = copy(value)
    result._typedunit_kind = label
    return result


def angle_order(unit) -> int:
    """Return one for plane angles, two for solid angles and zero otherwise."""
    registry = unit._REGISTRY
    root = registry.get_root_units(unit)[1]
    if root == registry.radian:
        return 1
    if root == registry.radian**2:
        return 2
    return 0


__all__ = [
    "SolidAngle",
    "Probability",
    "Force",
    "Acceleration",
    "Wavenumber",
    "InverseLength",
    "tag_kind",
    "Energy",
    "Time",
    "Power",
    "Watt",
    "Scalar",
    "Vector",
    "Matrix",
    "Float",
    "Finite",
    "NonZero",
    "Positive",
    "Negative",
    "NoUnit",
    "Voltage",
    "Current",
    "Resistance",
    "Temperature",
    "Length",
    "Volume",
    "FlowRate",
    "Frequency",
    "Angle",
    "Mass",
    "RefractiveIndex",
    "Dimensionless",
    "Responsitivity",
    "Viscosity",
    "Area",
    "ElectricField",
    "Velocity",
    "Ohm",
    "Concentration",
    "Particle",
    "ParticleFlux",
    "AnyUnit",
]


class UnitMeta(type):
    """
    Metaclass that makes isinstance(x, SomeUnit) return True
    when x is a pint.Quantity with the right dimensionality.
    """

    def __instancecheck__(cls, obj):
        if not isinstance(obj, Quantity):
            return False
        expected = getattr(cls, "_expected_dim", None)
        if expected is None:
            return True
        if cls in (Angle, SolidAngle):
            return angle_order(obj.units) == (1 if cls is Angle else 2)
        if cls is Probability:
            if not obj.dimensionless or angle_order(obj.units):
                return False
            values = np.asarray(obj.to("").magnitude)
            return not np.iscomplexobj(values) and bool(np.all((values >= 0) & (values <= 1)))
        return obj.check(expected)

    @lru_cache(maxsize=256)
    def __truediv__(cls, other):
        if not (isinstance(other, UnitMeta) and issubclass(other, BaseUnit)):
            return NotImplemented
        num = cls.__name__
        den = other.__name__
        name = f"{num}Per{den}"
        expected = (ureg.Unit(cls._expected_dim) / ureg.Unit(other._expected_dim))._units
        # Create a new subclass that uses the same metaclass
        return UnitMeta(name, (BaseUnit,), {"_expected_dim": expected})

    @lru_cache(maxsize=256)
    def __mul__(cls, other):
        if not (isinstance(other, UnitMeta) and issubclass(other, BaseUnit)):
            return NotImplemented
        a = cls.__name__
        b = other.__name__
        name = f"{a}Times{b}"
        expected = (ureg.Unit(cls._expected_dim) * ureg.Unit(other._expected_dim))._units
        return UnitMeta(name, (BaseUnit,), {"_expected_dim": expected})

    @lru_cache(maxsize=256)
    def __pow__(cls, power):
        if not isinstance(power, int):
            return NotImplemented
        name = f"{cls.__name__}Pow{power}"
        expected = (ureg.Unit(cls._expected_dim) ** power)._units
        return UnitMeta(name, (BaseUnit,), {"_expected_dim": expected})


def _typed_annotation(cls: type, metadata: tuple[Any, ...]) -> Any:
    """Create an annotation carrying shape and value validation metadata.

    Parameters
    ----------
    cls : type
        Unit class or no-unit marker being annotated.
    metadata : tuple
        Shape and value constraint markers.

    Returns
    -------
    typing.Annotated
        Annotation consumed by :func:`unit_validator`.

    Raises
    ------
    TypeError
        If a marker is not supported.
    """
    if len(metadata) == 1 and isinstance(metadata[0], tuple):
        metadata = metadata[0]

    valid_markers = (Scalar, Vector, Matrix, Tensor, *MARKERS)
    valid = all(
        marker in valid_markers
        or isinstance(marker, (ShapeSpec, *OPTIONS))
        or (
            get_origin(marker) in (Union, UnionType)
            and get_args(marker)
            and all(argument in (Positive, Negative) for argument in get_args(marker))
        )
        for marker in metadata
    )

    if not metadata or not valid:
        raise TypeError("Annotations require shape, numeric, or sign constraint markers.")

    return Annotated[(cls, *metadata)]


class NoUnit:
    """Marker requiring bare numeric values without Pint units.

    Use ``NoUnit[Scalar, Float]`` to require a bare floating-point scalar.
    """

    @classmethod
    def __class_getitem__(cls, *metadata: Any) -> Any:
        """Attach shape and value constraints to this marker.

        Parameters
        ----------
        metadata : type or ShapeSpec
            Shape, numeric, or sign constraint markers.

        Returns
        -------
        typing.Annotated
            No-unit annotation consumed by :func:`unit_validator`.
        """
        return _typed_annotation(cls, metadata)


class BaseUnit(metaclass=UnitMeta):
    _expected_dim: str | UnitsContainer | None = None

    @classmethod
    def __class_getitem__(cls, *metadata: Any) -> Any:
        """Attach shape and value contracts to a unit annotation.

        Parameters
        ----------
        metadata : type or ShapeSpec
            Shape marker, numeric marker, or sign marker. Multiple markers can
            be supplied, for example ``Watt[Vector, Float, Positive]``.

        Returns
        -------
        typing.Annotated
            Annotation carrying this unit class and the requested shape.

        Raises
        ------
        TypeError
            If a marker is not supported.
        """
        return _typed_annotation(cls, metadata)

    @classmethod
    def check(cls, value):
        """Check compatibility even under optimized Python."""
        if not isinstance(value, Quantity):
            raise AssertionError(
                f"Expected a pint Quantity [{cls._expected_dim}] instance, got {type(value)}"
            )
        if not isinstance(value, cls):
            raise AssertionError(
                f"Value units {value.dimensionality} do not match {cls.__name__} units"
            )
        return value


class Energy(BaseUnit):
    """Quantity specifically for energy units."""

    _expected_dim = "joule"


class Time(BaseUnit):
    """Quantity specifically for time units."""

    _expected_dim = "second"


class Power(BaseUnit):
    """Quantity specifically for power units."""

    _expected_dim = "watt"


Watt = Power
"""Alias for :class:`Power`, named after the SI unit."""


class Voltage(BaseUnit):
    """Quantity specifically for voltage units."""

    _expected_dim = "volt"


class Current(BaseUnit):
    """Quantity specifically for current units."""

    _expected_dim = "ampere"


class Resistance(BaseUnit):
    """Quantity specifically for resistance units."""

    _expected_dim = "ohm"


class Temperature(BaseUnit):
    """Quantity specifically for temperature units."""

    _expected_dim = "kelvin"


class Length(BaseUnit):
    """Quantity specifically for length units."""

    _expected_dim = "meter"


class Volume(BaseUnit):
    """Quantity specifically for volume units."""

    _expected_dim = "liter"


class FlowRate(BaseUnit):
    """Quantity specifically for flow rate units."""

    _expected_dim = "liter / second"


class Frequency(BaseUnit):
    """Quantity specifically for frequency units."""

    _expected_dim = "hertz"


class Angle(BaseUnit):
    """Quantity specifically for angle units."""

    _expected_dim = "degree"


class Mass(BaseUnit):
    """Quantity specifically for mass units."""

    _expected_dim = "kilogram"


class RefractiveIndex(BaseUnit):
    """Quantity specifically for refractive index units."""

    _expected_dim = "refractive_index_units"


class Dimensionless(BaseUnit):
    """Quantity specifically for dimensionless units."""

    _expected_dim = ""


class Responsitivity(BaseUnit):
    """Quantity specifically for responsitivity units."""

    _expected_dim = "ampere / watt"


class Viscosity(BaseUnit):
    """Quantity specifically for viscosity units."""

    _expected_dim = "pascal * second"


class Area(BaseUnit):
    """Quantity with dimensions of squared length."""

    _expected_dim = "meter * meter"


class ElectricField(BaseUnit):
    """Quantity specifically for electric field units."""

    _expected_dim = "volt / meter"


class Velocity(BaseUnit):
    """Quantity specifically for velocity units."""

    _expected_dim = "meter / second"


class Ohm(BaseUnit):
    """Quantity specifically for resistance units."""

    _expected_dim = "ohm"


class Concentration(BaseUnit):
    """Quantity specifically for concentration units."""

    _expected_dim = "particle / liter"


class Particle(BaseUnit):
    """Quantity specifically for particle units."""

    _expected_dim = "particle"


class ParticleFlux(BaseUnit):
    """Quantity specifically for particle flux units."""

    _expected_dim = "particle / second"


class AnyUnit(BaseUnit):
    """Quantity that can have any unit."""

    _expected_dim = None  # Accept any dimensionality


class SolidAngle(BaseUnit):
    """Explicit solid angle."""

    _expected_dim = "steradian"


class Probability(BaseUnit):
    """Dimensionless probability in the closed interval [0, 1]."""

    _expected_dim = ""


class Force(BaseUnit):
    """Force in units compatible with newtons."""

    _expected_dim = "newton"


class Acceleration(BaseUnit):
    """Acceleration in length per squared time."""

    _expected_dim = "meter / second ** 2"


class InverseLength(BaseUnit):
    """Reciprocal length."""

    _expected_dim = "1 / meter"


Wavenumber = InverseLength
