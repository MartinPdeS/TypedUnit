"""The optional plugin infers force from mass and acceleration."""

from TypedUnit import Energy, Mass, Acceleration


def invalid(mass: Mass, acceleration: Acceleration) -> Energy:
    """A force cannot be used as energy."""
    return mass * acceleration
