"""Local Pint registry. Global integrations are opt-in."""

from pint import UnitRegistry

ureg = UnitRegistry(autoconvert_offset_to_baseunit=True)


ureg.define("photoelectron = [Float64]")  # Define a custom unit 'photoelectron'
ureg.define("event = [Int64]")  # Define a custom unit 'events'
ureg.define("sqrt_hertz = Hz**0.5")
ureg.define("bit_bins = ![Int64]")
ureg.define("dB_per_Hz = dB / hertz")


ureg.AU = ureg.dimensionless  # type: ignore[attr-defined]


def setup_matplotlib() -> None:
    """Register TypedUnit quantities with Matplotlib."""
    ureg.setup_matplotlib()


def set_application_registry() -> None:
    """Use TypedUnit as Pint's process-wide application registry."""
    from pint import set_application_registry as register

    register(ureg)


def setup_pandas() -> None:
    """Enable pandas Pint arrays using this registry."""
    import pint_pandas

    pint_pandas.PintType.ureg = ureg
