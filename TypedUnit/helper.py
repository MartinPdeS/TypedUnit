"""Public runtime annotation validators."""

import inspect
from functools import wraps
from typing import Any, Callable, ParamSpec, TypeVar, get_type_hints
from .compiler import compile_hint
from .exceptions import AnnotationError, TypedUnitError

P = ParamSpec("P")
R = TypeVar("R")


def validate_annotation(value: Any, *, annotation: Any, name: str) -> None:
    """Check one value against an annotation without converting the input."""
    plan = compile_hint(annotation)
    if plan is None:
        raise AnnotationError(f"Unsupported TypedUnit annotation: {annotation!r}.")
    plan.apply(value, name=name, bindings={})


def _decorate(function, *, normalize):
    """Compile the signature once and share symbolic axes within each call."""
    signature = inspect.signature(function)
    plans = {
        key: plan
        for key, hint in get_type_hints(function, include_extras=True).items()
        if (plan := compile_hint(hint))
    }
    output = plans.pop("return", None)

    def prepare(args, kwargs):
        bindings = {}
        bound = signature.bind(*args, **kwargs)
        bound.apply_defaults()
        for key, plan in plans.items():
            value = bound.arguments[key]
            kind = signature.parameters[key].kind
            if kind is inspect.Parameter.VAR_POSITIONAL:
                result = tuple(
                    plan.apply(item, name=f"{key}[{i}]", bindings=bindings, normalize=normalize)
                    for i, item in enumerate(value)
                )
            elif kind is inspect.Parameter.VAR_KEYWORD:
                result = {
                    k: plan.apply(item, name=k, bindings=bindings, normalize=normalize)
                    for k, item in value.items()
                }
            else:
                result = plan.apply(value, name=key, bindings=bindings, normalize=normalize)
            if normalize:
                bound.arguments[key] = result
        return bindings, bound

    if inspect.iscoroutinefunction(function):

        @wraps(function)
        async def async_wrapper(*args, **kwargs):
            bindings, bound = prepare(args, kwargs)
            result = (
                await function(*bound.args, **bound.kwargs)
                if normalize
                else await function(*args, **kwargs)
            )
            return output.apply(result, name="return", bindings=bindings) if output else result

        return async_wrapper

    @wraps(function)
    def wrapper(*args, **kwargs):
        try:
            bindings, bound = prepare(args, kwargs)
            result = (
                function(*bound.args, **bound.kwargs) if normalize else function(*args, **kwargs)
            )
            return output.apply(result, name="return", bindings=bindings) if output else result
        except TypedUnitError as error:
            error.details.setdefault("function", function.__qualname__)
            raise

    return wrapper


def unit_validator(function: Callable[P, R]) -> Callable[P, R]:
    """Validate annotated inputs and results while preserving the original values."""
    return _decorate(function, normalize=False)


validate_units = unit_validator


def normalize_units(function: Callable[P, R]) -> Callable[P, R]:
    """Pass magnitudes for parameters marked To. Results are validated unchanged."""
    return _decorate(function, normalize=True)
