"""Expect two assignment errors and one call error."""

from TypedUnit import Length, Time, Energy, ureg, validate_units


@validate_units
def consume(*, distance: Length) -> None:
    """Accept only a length."""


duration: Time = 1 * ureg.second
distance: Length = duration
energy: Energy = (2 * ureg.meter) / duration
consume(distance=duration)
