"""Both checkers must infer these physical types."""

from typing import Annotated
from TypedUnit import Positive, Shape, Finite, Scalar
from TypedUnit import Length, Time, Velocity, Energy, Power, ureg, validate_units, to_magnitude


@validate_units
def speed(*, distance: Length, duration: Time) -> Velocity:
    """Return mean velocity."""
    return distance / duration


distance: Length = 2 * ureg.meter
duration: Time = 3 * ureg.second
velocity: Velocity = speed(distance=distance, duration=duration)
energy: Energy = 4 * ureg.joule
power: Power = energy / duration
meters = to_magnitude(distance, unit="meter", name="distance")
converted: Length = distance.to("mm")


@validate_units
def check_sample(
    *, point: Annotated[Length, Shape(3), Finite], scale: Length[Scalar, Positive]
) -> Length:
    """Check physical types and retain runtime shape constraints."""
    return point
