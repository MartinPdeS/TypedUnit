TypedUnit
=========

.. image:: https://raw.githubusercontent.com/MartinPdeS/TypedUnit/HEAD/docs/images/logo.svg
   :alt: TypedUnit logo
   :width: 100%

.. list-table::
   :width: 100%
   :widths: 35 65
   :header-rows: 1

   * - Badge
     - Status
   * - Python versions
     - |mps-python|
   * - Documentation
     - |mps-docs|
   * - Tests
     - |mps-ci| |mps-coverage|
   * - PyPI
     - |mps-pypi| |mps-downloads|
   * - Conda
     - |mps-conda| |mps-conda-downloads| |mps-conda-release|

A package wrapping pint for handling typed units in Python.

Express the physical dimensions of function arguments using Python annotations. The
example divides energy by time, converts the result to watts, and shows where a
length argument would fail validation.

See the `usage guide <https://github.com/MartinPdeS/TypedUnit/blob/HEAD/USAGE.rst>`__ for further examples and implementation details.

Installation
------------

Requires Python ``>=3.10``.

.. code-block:: console

   $ python -m pip install TypedUnit

Install from the ``martinpdes`` Conda channel:

.. code-block:: console

   $ conda install -c martinpdes typedunit

For an editable source installation:

.. code-block:: console

   $ git clone https://github.com/MartinPdeS/TypedUnit.git
   $ cd TypedUnit
   $ python -m pip install -e .

Validate the units of a power calculation
-----------------------------------------

.. code-block:: python

   """
   Workflow - 0
   ============
   This shows how to use TypedUnits for unit validation in a function.
   """
   from TypedUnit import Energy, Time, Power, validate_units, ureg

   # Normal Pint instantiation
   energy = 100 * ureg.joule
   time = 10 * ureg.second

   # But now isinstance works!
   assert isinstance(energy, Energy)  # True
   assert isinstance(time, Time)      # True

   @validate_units
   def calculate_power(energy: Energy, time: Time) -> Power:
       """Function with automatic unit validation."""
       return (energy / time).to(ureg.watt)

   # This works
   power = calculate_power(energy, time)
   print(f"Power: {power}")

   # This fails with clear error message
   length = 5 * ureg.meter
   # calculate_power(length, time)  # TypeError: Expected Energy,

Documentation
-------------

Use the `TypedUnit documentation <https://martinpdes.github.io/TypedUnit/>`__ to work through
examples and look up the inputs and return values of individual functions.

Contributing
------------

Bug reports, worked examples, and documentation corrections are welcome.
To set up a development checkout and run the tests, follow the `contributing guide <https://github.com/MartinPdeS/TypedUnit/blob/HEAD/CONTRIBUTING.md>`__.

Contact
-------

For questions, contact `Martin Poinsinet de Sivry-Houle <mailto:martin.poinsinet.de.sivry@gmail.com?subject=TypedUnit>`__.

License
-------

See the `TypedUnit license <https://github.com/MartinPdeS/TypedUnit/blob/HEAD/LICENSE>`__ for terms of use.

.. |mps-python| image:: https://img.shields.io/pypi/pyversions/typedunit.svg
   :alt: Supported Python versions
   :target: https://pypi.org/project/typedunit/

.. |mps-pypi| image:: https://img.shields.io/pypi/v/typedunit.svg
   :alt: PyPI version
   :target: https://pypi.org/project/typedunit/

.. |mps-downloads| image:: https://img.shields.io/pypi/dm/typedunit.svg
   :alt: Monthly PyPI downloads
   :target: https://pypistats.org/packages/typedunit

.. |mps-docs| image:: https://github.com/MartinPdeS/TypedUnit/actions/workflows/deploy_documentation.yml/badge.svg
   :alt: Documentation
   :target: https://martinpdes.github.io/TypedUnit/

.. |mps-ci| image:: https://github.com/MartinPdeS/TypedUnit/actions/workflows/tests.yml/badge.svg
   :alt: Tests
   :target: https://github.com/MartinPdeS/TypedUnit/actions/workflows/tests.yml

.. |mps-coverage| image:: https://raw.githubusercontent.com/MartinPdeS/TypedUnit/python-coverage-comment-action-data/badge.svg
   :alt: Test coverage
   :target: https://htmlpreview.github.io/?https://github.com/MartinPdeS/TypedUnit/blob/python-coverage-comment-action-data/htmlcov/index.html

.. |mps-conda| image:: https://anaconda.org/martinpdes/typedunit/badges/version.svg
   :alt: Anaconda version
   :target: https://anaconda.org/martinpdes/typedunit

.. |mps-conda-downloads| image:: https://anaconda.org/martinpdes/typedunit/badges/downloads.svg
   :alt: Anaconda downloads
   :target: https://anaconda.org/martinpdes/typedunit

.. |mps-conda-release| image:: https://anaconda.org/martinpdes/typedunit/badges/latest_release_relative_date.svg
   :alt: Latest Anaconda release
   :target: https://anaconda.org/martinpdes/typedunit
