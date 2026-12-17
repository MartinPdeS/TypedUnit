"""Public contract regressions."""

import asyncio
import subprocess
import sys
from dataclasses import dataclass
from pydantic import BaseModel, ValidationError
import numpy as np
import pytest
import TypedUnit as t


def test_optimized():
    """Validation survives optimized execution."""
    subprocess.run(
        [
            sys.executable,
            "-O",
            "-c",
            """
from TypedUnit import Length, ureg, validate_units
@validate_units
def consume(value: Length):
    raise RuntimeError("invalid argument reached body")
try:
    consume(1 * ureg.kg)
except ValueError:
    pass
""",
        ],
        check=True,
    )


def test_union():
    """Preserve each alternative's shape."""

    @t.validate_units
    def accept(value: t.Length[t.Scalar] | t.Time[t.Vector]):
        return value

    accept(1 * t.ureg.m)
    accept([1] * t.ureg.s)
    for value in (1 * t.ureg.kg, [1] * t.ureg.m, 1 * t.ureg.s):
        with pytest.raises(ValueError):
            accept(value)


def test_angles():
    """Angles require explicit plane-angle units."""
    for unit in ("deg", "radian", "rad"):
        for value in (t.ureg.dimensionless, t.ureg.percent, t.ureg.sr):
            with pytest.raises(ValueError):
                t.validate_quantity(1 * value, unit=unit, name="angle")
            assert not isinstance(1 * value, t.Angle)


def test_algebra():
    """Nested division respects grouping."""
    assert isinstance(1 * t.ureg.s, t.Length / (t.Length / t.Time))


def test_returns():
    """Check returned quantities."""

    @t.validate_units
    def invalid() -> t.Length:
        return 2 * t.ureg.s

    with pytest.raises(ValueError, match="return"):
        invalid()


@pytest.mark.parametrize("scale,unit", [(500, "nm"), (0.5, "um")])
def test_kernel_conversion(scale, unit):
    """SI magnitudes preserve scalar and non-contiguous array shapes."""
    for shape in [(), (1,), (0,), (2, 3)]:
        values = np.full(shape, scale)
        if shape:
            values = values[..., ::-1]
        quantity = t.ureg.Quantity(values, unit)
        result = t.to_magnitude(
            quantity, unit="meter", name="length", shape=shape, dtype=np.float64, positive=True
        )
        assert result.shape == shape
        np.testing.assert_allclose(result, 5e-7, rtol=1e-14)
        np.testing.assert_equal(quantity.magnitude, values)
    with pytest.raises(t.ConstraintViolationError):
        t.to_magnitude((1 + 2j) * t.ureg.m, unit="m", name="x", dtype=float)


def test_symbolic_shapes():
    """Axes span inputs and results and reset for each call."""

    @t.validate_units
    def compute(
        positions: t.Length[t.Shape("N", 3)], radii: t.Length[t.Shape("N")], wrong=False
    ) -> t.Length[t.Shape("N")]:
        return radii[:1] if wrong else radii

    for size in (2, 4):
        positions = np.ones((size, 3)) * t.ureg.m
        radii = np.ones(size) * t.ureg.mm
        assert compute(positions, radii) is radii
        with pytest.raises(t.ShapeMismatchError) as error:
            compute(positions, radii[:1])
        assert error.value.details["source"] == "positions"
        with pytest.raises(t.ShapeMismatchError, match="return"):
            compute(positions, radii, True)


def test_constraints():
    """Exercise numeric, sampling and layout markers on valid and invalid data."""
    for marker, good, bad in [
        (t.Integer, [1], [1.5]),
        (t.Real, [1.0], [1j]),
        (t.Complex, [1j], [1]),
        (t.Float64, [1.0], np.ones(2, dtype=np.float32)),
        (t.NonNegative, [0], [-1]),
        (t.Increasing, [0, 1], np.array([2, 1], dtype=np.uint8)),
        (t.Decreasing, [1, 0], [1, 1]),
        (t.Unique, [1, 2], [1, 1]),
        (t.UniformlySpaced, [1, 2, 3], [1, 2, 4]),
        (t.LogSpaced, [1, 2, 4], [0, 2, 4]),
        (t.Contiguous, np.ones(3), np.ones(6)[::2]),
        (t.Writable, np.ones(2), np.broadcast_to(1.0, (2,))),
        (t.Range(0, 1, "meter"), [0, 100], [101]),
        (t.GreaterThan(0), [1], [0]),
        (t.LessThan(1), [0], [1]),
    ]:
        annotation = t.Length[t.Tensor, marker]
        t.validate_annotation(t.ureg.Quantity(good, "cm"), annotation=annotation, name="x")
        with pytest.raises(t.ConstraintViolationError):
            t.validate_annotation(t.ureg.Quantity(bad, "cm"), annotation=annotation, name="x")
    with pytest.raises(t.ConstraintViolationError) as error:
        t.validate_annotation([1, 0, -1] * t.ureg.m, annotation=t.Length[t.Positive], name="r")
    assert error.value.details["indices"] == [(1,), (2,)]


def test_normalization():
    """Only normalization replaces quantities. Bounds use the specified units."""

    @t.normalize_units
    def kernel(
        angle: t.Angle[t.Vector, t.To("rad"), t.Range(0, 180, "degree")],
        length: t.Length[t.Scalar, t.To("meter")],
    ):
        return angle, length

    angles, length = kernel([0, 90] * t.ureg.degree, 500 * t.ureg.nm)
    np.testing.assert_allclose(angles, [0, np.pi / 2])
    assert np.isscalar(length) and np.isclose(length, 5e-7, atol=0)
    with pytest.raises(t.ConstraintViolationError):
        kernel([181] * t.ureg.degree, 1 * t.ureg.m)


def test_physical_kinds():
    """Semantic labels distinguish identical dimensions."""
    energy = 1 * t.ureg.joule
    torque = t.tag_kind(energy, label="torque")
    annotation = t.Energy[t.Kind("torque")]
    t.validate_annotation(torque, annotation=annotation, name="tau")
    with pytest.raises(t.PhysicalKindError):
        t.validate_annotation(energy, annotation=annotation, name="tau")
    assert isinstance(50 * t.ureg.percent, t.Probability)
    assert not isinstance(110 * t.ureg.percent, t.Probability)
    assert isinstance(1 * t.ureg.sr, t.SolidAngle)
    assert (t.Length / t.Time) is (t.Length / t.Time)
    assert isinstance(1 / t.ureg.m, t.Length**-1)


def test_integrations():
    """Use actual dataclass and Pydantic v2 models."""

    @dataclass
    class Pair:
        left: t.Length[t.Shape("N")]
        right: t.Length[t.Shape("N")]
        __post_init__ = t.validate_dataclass

    with pytest.raises(t.ShapeMismatchError):
        Pair([2] * t.ureg.m, [1, 2] * t.ureg.m)

    class Model(BaseModel):
        radius: t.pydantic_field(t.Length[t.Positive], name="radius")

    assert Model(radius=2 * t.ureg.mm).radius == 2 * t.ureg.mm
    with pytest.raises(ValidationError):
        Model(radius=-1 * t.ureg.mm)


def test_import():
    """Import leaves application registry and optional libraries alone."""
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
import sys
from dataclasses import dataclass
from pydantic import BaseModel, ValidationError
import pint
registry = pint.get_application_registry().get()
import TypedUnit
assert pint.get_application_registry().get() is registry
assert 'matplotlib' not in sys.modules and 'pint_pandas' not in sys.modules
TypedUnit.setup_matplotlib()
TypedUnit.setup_pandas()
TypedUnit.set_application_registry()
assert pint.get_application_registry().get() is TypedUnit.ureg
""",
        ],
        check=True,
    )


def test_mixed_union():
    """Support PyOptik's quantity or explicit scalar boundary."""

    @t.validate_units
    def accept(value: t.Length | float):
        return value

    assert accept(0.5) == 0.5
    assert accept(1 * t.ureg.m) == 1 * t.ureg.m
    with pytest.raises(t.DimensionalityError):
        accept(2 * t.ureg.s)


def test_rollback_and_validation_only():
    """A failed alternative cannot leak axes. Validation preserves identity."""

    @t.validate_units
    def trial(
        value: t.Length[t.Shape("N"), t.Positive] | t.Length[t.Shape("M"), t.To("m")],
        other: t.Length[t.Shape("N")],
    ):
        return value

    vector = [-1] * t.ureg.cm
    assert trial(vector, [1, 2] * t.ureg.m) is vector


def test_shape_composition():
    """Repeated axes, empty arrays and binary numeric safety."""
    assert t.Shape("N", "N").matches((0, 0))
    assert not t.Shape("N", "N").matches((2, 3))
    with pytest.raises(t.ConstraintViolationError):
        t.to_magnitude(1e100 * t.ureg.m, unit="m", name="r", dtype=np.float32)
    with pytest.raises(t.AnnotationError):
        t.validate_annotation(1 * t.ureg.mm, annotation=t.Length[t.Scalar, t.Vector], name="r")


def test_async_and_variadic():
    """Validate all variadic inputs and the resolved coroutine result."""

    @t.validate_units
    async def total(*values: t.Length, **extra: t.Length) -> t.Length:
        return sum(values) + sum(extra.values())

    assert asyncio.run(total(1 * t.ureg.m, other=2 * t.ureg.m)) == 3 * t.ureg.m
    with pytest.raises(t.DimensionalityError):
        asyncio.run(total(1 * t.ureg.s))
    with pytest.raises(t.DimensionalityError):
        asyncio.run(total(1 * t.ureg.m, other=2 * t.ureg.s))
    with pytest.raises(t.DimensionalityError, match="return"):
        asyncio.run(total())
