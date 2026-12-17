"""Value-constraint markers for unit annotations."""

from dataclasses import dataclass


class Float:
    """Marker requiring a real floating-point magnitude."""


class Finite:
    """Marker requiring every magnitude to be finite."""


class NonZero:
    """Marker requiring every magnitude to be nonzero."""


class Positive:
    """Marker requiring every magnitude to be strictly positive."""


class Negative:
    """Marker requiring every magnitude to be strictly negative."""


class NonNegative:
    """Require magnitudes greater than or equal to zero."""


class Real:
    """Require a real numeric dtype."""


class Complex:
    """Require a complex dtype."""


class Integer:
    """Require an integer dtype."""


class Float64:
    """Require double precision real magnitudes."""


class Increasing:
    """Require a strictly increasing vector."""


class Decreasing:
    """Require a strictly decreasing vector."""


class Unique:
    """Require distinct elements."""


class UniformlySpaced:
    """Require constant nonzero differences within relative tolerance 1e-6."""


class LogSpaced:
    """Require positive values with constant nonzero log differences."""


class Contiguous:
    """Require C-contiguous storage."""


class Writable:
    """Require writable array storage."""


@dataclass(frozen=True)
class Range:
    """Inclusive bounds in the given unit or the magnitude's current unit."""

    minimum: float
    maximum: float
    unit: str | None = None

    def __post_init__(self):
        if not self.minimum <= self.maximum:
            raise ValueError("Invalid range bounds")


@dataclass(frozen=True)
class GreaterThan:
    """Exclusive lower bound."""

    minimum: float
    unit: str | None = None


@dataclass(frozen=True)
class LessThan:
    """Exclusive upper bound."""

    maximum: float
    unit: str | None = None


@dataclass(frozen=True)
class To:
    """Convert to this unit before numerical validation."""

    unit: str


@dataclass(frozen=True)
class Kind:
    """Require an explicit physical label supplied by tag_kind."""

    label: str


MARKERS = (
    Float,
    Finite,
    NonZero,
    Positive,
    Negative,
    NonNegative,
    Real,
    Complex,
    Integer,
    Float64,
    Increasing,
    Decreasing,
    Unique,
    UniformlySpaced,
    LogSpaced,
    Contiguous,
    Writable,
)
OPTIONS = (Range, GreaterThan, LessThan, To, Kind)
__all__ = [marker.__name__ for marker in MARKERS + OPTIONS]
