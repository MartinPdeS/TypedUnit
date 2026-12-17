"""Optional record and model validators."""

from dataclasses import fields
from typing import Annotated, get_type_hints
from .compiler import compile_hint
from .exceptions import AnnotationError


def validate_dataclass(instance) -> None:
    """Check all annotated dataclass fields together, typically in __post_init__."""
    hints = get_type_hints(type(instance), include_extras=True)
    bindings: dict[str, tuple[int, str]] = {}
    for field in fields(instance):
        plan = compile_hint(hints[field.name])
        if plan:
            plan.apply(getattr(instance, field.name), name=field.name, bindings=bindings)


def pydantic_field(annotation, *, name: str):
    """Build a Pydantic v2 field for an existing quantity, preserving its value.

    Parameters
    ----------
    annotation : object
        TypedUnit annotation. Symbolic axes are local to this field.
    name : str
        Parameter path for validation errors.

    Returns
    -------
    typing.Annotated
        Annotation for Python-mode Pydantic models.
    """
    from pydantic import PlainValidator

    plan = compile_hint(annotation)
    if not plan:
        raise AnnotationError(f"Unsupported TypedUnit annotation {annotation}")

    def validate(value):
        return plan.apply(value, name=name, bindings={})

    return Annotated[annotation, PlainValidator(validate)]
