"""Public validation errors with machine-readable details."""


class TypedUnitError(ValueError):
    """Validation failure with a parameter path and structured context."""

    def __init__(self, message: str, *, name: str = "", **details):
        super().__init__(f"Parameter '{name}' {message}" if name else message)
        self.name = name
        self.details = details


class DimensionalityError(TypedUnitError):
    """A quantity has incompatible dimensions."""


class PhysicalKindError(DimensionalityError):
    """A physical kind does not match."""


class ShapeMismatchError(TypedUnitError):
    """Array dimensions disagree."""


class ConstraintViolationError(TypedUnitError):
    """A numerical or layout constraint failed."""


class RegistryMismatchError(TypedUnitError):
    """A quantity belongs to another registry."""


class AnnotationError(TypedUnitError, TypeError):
    """An annotation cannot be compiled."""
