"""Physical quantities and runtime validation."""

from . import constraints, units, shapes
from .constraints import *
from .exceptions import (
    AnnotationError,
    ConstraintViolationError,
    DimensionalityError,
    PhysicalKindError,
    RegistryMismatchError,
    ShapeMismatchError,
    TypedUnitError,
)
from .helper import normalize_units, unit_validator, validate_annotation, validate_units
from .integrations import validate_dataclass, pydantic_field
from .registry import set_application_registry, setup_matplotlib, setup_pandas, ureg
from .shapes import *
from .units import *
from .units import Quantity
from .validation import to_magnitude, validate_quantity

try:
    from ._version import __version__
except ImportError:
    __version__ = "0.0.0"

__all__ = list(
    dict.fromkeys(
        [
            *constraints.__all__,
            *units.__all__,
            *shapes.__all__,
            "validate_dataclass",
            "pydantic_field",
            "Quantity",
            "ureg",
            "setup_matplotlib",
            "setup_pandas",
            "set_application_registry",
            "normalize_units",
            "unit_validator",
            "validate_annotation",
            "validate_units",
            "to_magnitude",
            "validate_quantity",
            "AnnotationError",
            "ConstraintViolationError",
            "DimensionalityError",
            "PhysicalKindError",
            "RegistryMismatchError",
            "ShapeMismatchError",
            "TypedUnitError",
        ]
    )
)
