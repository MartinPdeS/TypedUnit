TypedUnit usage guide
=====================

First calculation
-----------------

Create values with the shared ``ureg`` registry, annotate a function's inputs,
and add ``@unit_validator``:

.. code-block:: python

   from TypedUnit import Energy, Power, Time, unit_validator, ureg

   @unit_validator
   def average_power(*, energy: Energy, duration: Time) -> Power:
       """Calculate average power from energy and elapsed time.

       Parameters
       ----------
       energy : Energy
           Input energy, with units compatible with joules.
       duration : Time
           Elapsed time, with units compatible with seconds; must be nonzero.

       Returns
       -------
       Power
           Average power expressed in watts.
       """
       return (energy / duration).to(ureg.watt)

   energy = 100 * ureg.joule

   duration = 10 * ureg.second

   power = average_power(
       energy=energy,
       duration=duration,
   )

   print(f"Average power: {power}")

Output:

.. code-block:: text

   Average power: 10.0 watt

The inputs remain Pint quantities. The annotation describes their physical
meaning; ``.to(ureg.watt)`` explicitly selects the output unit.

Catch a dimensional mistake
---------------------------

Using the function above, pass a length where an energy is required:

.. code-block:: python

   try:
       average_power(
           energy=5 * ureg.meter,
           duration=duration,
       )
   except ValueError as error:
       print(f"Invalid input: {error}")

Output:

.. code-block:: text

   Invalid input: Parameter 'energy' must have units compatible with Energy.

Validation runs before the function body. It checks dimensional compatibility,
so an energy in kilojoules is valid without an automatic conversion to joules.
Use additional constraints when a value must also be finite, nonzero, or positive.

Validate array shapes and values
--------------------------------

Combine a physical type with shape and value markers. This function accepts
exactly three finite, positive floating-point power samples:

.. code-block:: python

   import numpy as np
   from TypedUnit import Finite, Float, Positive, Power, Vector, unit_validator, ureg

   @unit_validator
   def mean_power(*, samples: Power[Vector[3], Float, Finite, Positive]) -> Power:
       """Calculate the mean of three positive power samples.

       Parameters
       ----------
       samples : Power[Vector[3], Float, Finite, Positive]
           Three finite, strictly positive floating-point power values.

       Returns
       -------
       Power
           Mean power expressed in watts.
       """
       return samples.mean().to(ureg.watt)

   samples = np.array([1.0, 2.0, 3.0]) * ureg.milliwatt

   power = mean_power(samples=samples)

   print(f"Mean power: {power}")

Output:

.. code-block:: text

   Mean power: 0.002 watt

``Scalar`` requires a zero-dimensional magnitude, ``Vector`` a one-dimensional
magnitude, and ``Matrix`` a two-dimensional magnitude. Use ``Vector[n]`` or
``Matrix[rows, columns]`` for exact sizes. Constraints apply to every magnitude;
``Float`` requires floating-point values rather than converting integers.

See the `validation guide <https://martinpdes.github.io/TypedUnit/guide/validation.html>`_
for optional inputs, collections, sign unions, and additional examples.

Validate a quantity directly
----------------------------

Use ``validate_quantity`` when you need an explicit validation step instead
of a decorated function:

.. code-block:: python

   from TypedUnit import ureg, validate_quantity

   wavelength = 850 * ureg.nanometer

   validate_quantity(
       value=wavelength,
       unit="m",
       name="wavelength",
       registry=ureg,
       shape=(),
       positive=True,
   )

   print(f"Validated wavelength: {wavelength}")

Output:

.. code-block:: text

   Validated wavelength: 850 nanometer

The function returns ``None`` and leaves the original quantity and its units
unchanged. Here it requires a finite, positive scalar length from ``ureg``.
Omit ``registry`` to accept quantities from any Pint registry; omit ``shape``
to leave the shape unrestricted. Nonfinite values are rejected by default.

Physical types and conventions
------------------------------

Some of the available dimensional types are:

.. list-table::
   :widths: 25 75
   :header-rows: 1

   * - Domain
     - Types
   * - Energy and time
     - ``Energy``, ``Power`` (also ``Watt``), ``Time``, ``Frequency``
   * - Space and motion
     - ``Length``, ``Area``, ``Volume``, ``Velocity``, ``Angle``
   * - Electrical
     - ``Voltage``, ``Current``, ``Resistance``, ``Ohm``
   * - Matter and flow
     - ``Mass``, ``Concentration``, ``FlowRate``, ``Viscosity``, ``Temperature``
   * - Optical and dimensionless
     - ``ElectricField``, ``RefractiveIndex``, ``Dimensionless``

Types describe dimensionality rather than a specific display unit. Construct
values with ``3 * ureg.joule``, rather than calling ``Energy(...)``. You can
also compose dimensional types:

.. code-block:: python

   from TypedUnit import Energy, Time, ureg

   EnergyPerTime = Energy / Time

   power = 2 * ureg.watt

   print(f"Has power dimensions: {isinstance(power, EnergyPerTime)}")

Output:

.. code-block:: text

   Has power dimensions: True

Use ``Dimensionless`` for dimensionless Pint quantities. Use ``NoUnit`` when
an input must be a bare number and Pint quantities must be rejected, including
dimensionless quantities. For example, ``NoUnit[Scalar, Float, Positive]``
describes a bare positive floating-point scalar.

The `unit reference <https://martinpdes.github.io/TypedUnit/units.html>`_
lists the available types.

Common issues
-------------

* **An annotation alone does not validate a function.** Add ``@unit_validator``
  to check supported input annotations at call time. Ordinary ``str`` and
  ``int`` annotations are ignored. TypedUnit return annotations are checked.
* **Runtime checks are distinct from static analysis.** The stubs cover common
  physical types. Shape constraints are checked at runtime.
* **Compatible dimensions do not imply the same physical meaning.** Checks
  cannot distinguish quantities that share dimensions, such as frequency
  and angular frequency. Use ``Kind`` and ``tag_kind`` for explicit labels.
* **Keep registry ownership consistent.** Prefer ``TypedUnit.ureg`` throughout
  an application. Quantities from different Pint registries can fail when
  combined, even if their dimensions match.
* **A one-element array is not a scalar.** ``Scalar`` requires shape ``()``;
  an array with shape ``(1,)`` is a vector.
* **A bare number has no physical units.** Attach units to dimensional inputs,
  or use ``NoUnit`` for deliberately unitless inputs.

Read the `Pint integration guide <https://martinpdes.github.io/TypedUnit/guide/pint.html>`_
for registry and conversion conventions.
