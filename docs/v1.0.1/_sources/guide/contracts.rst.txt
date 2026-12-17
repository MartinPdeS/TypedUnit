Scientific contracts
====================

Migration
---------

Decorators now check TypedUnit return annotations, including those on async
functions. Mixed unit unions are checked branch by branch. Unsupported
containers containing TypedUnit annotations fail during decoration.
A plane angle needs angular units such as degrees or radians. Percentages,
bare dimensionless quantities and solid angles no longer qualify.

Importing TypedUnit leaves Pint's application registry unchanged. Call
``set_application_registry()`` at application startup if you need that
global behavior, including when restoring quantities through Pint's default
registry. Install the ``plot`` or ``pandas`` extra and call ``setup_matplotlib()``
or ``setup_pandas()`` to enable those integrations.

Shared shape constraints
------------------------

.. code-block:: python

   import numpy as np
   from TypedUnit import Length, Shape, Finite, Positive, validate_units, ureg

   @validate_units
   def diameters(
       *, positions: Length[Shape("N", 3)],
       radii: Length[Shape("N"), Finite, Positive],
   ) -> Length[Shape("N")]:
       """Return one diameter per particle."""
       return 2 * radii

   positions = np.zeros((2, 3)) * ureg.mm
   radii = np.array([50, 75]) * ureg.nm
   print(diameters(positions=positions, radii=radii))

A name binds to its first observed axis length for one call. Every subsequent
occurrence must match it, including in the result. A failed union alternative
discards its bindings. The first successful alternative wins. Use ``None``
for an independent wildcard, ``Scalar`` for shape ``()``, or ``Tensor``
for any positive rank. Empty axes are allowed. Lists and homogeneous tuples
are checked element by element.

Numerical kernels
-----------------

.. code-block:: python

   import numpy as np
   from TypedUnit import Angle, Vector, Range, To, normalize_units, to_magnitude, ureg

   @normalize_units
   def cosine(*, angles: Angle[Vector, To("rad"), Range(0, 180, unit="deg")]):
       """Calculate cosines from radians."""
       return np.cos(angles)

   angles = np.array([0, 90, 180]) * ureg.degree
   print(cosine(angles=angles))
   lengths = np.array([500, 600]) * ureg.nm
   meters = to_magnitude(lengths, name="lengths", unit="m", shape=(None,),
                         dtype=np.float64, positive=True)
   print(meters)

``validate_units`` always passes the original values. ``normalize_units``
replaces only inputs marked with ``To`` by NumPy scalars or arrays.
Both check constraints in the target unit when given. A bound with its own
unit overrides this choice. Returns are never converted. ``to_magnitude``
always returns an array, even for scalar input, and checks finiteness by
default. Storage may be shared. Copy before mutating if necessary.

Use ``Real``, ``Complex``, ``Integer``, ``Float``, ``Float64``, ``Contiguous``
or ``Writable`` for dtype and layout checks. Value checks include ``Finite``,
``Positive``, ``Negative``, ``NonNegative``, ``NonZero``, inclusive ``Range``,
exclusive ``GreaterThan`` and ``LessThan``, and ``Unique``.
``Increasing`` and ``Decreasing`` enforce strict order on vectors.
``UniformlySpaced`` and ``LogSpaced`` compare consecutive differences
against the first with relative tolerance 1e-6 and zero absolute tolerance.
Both require at least two finite points and nonzero spacing. Log spacing
requires positive samples. Combine a sign constraint with ``Finite``
when infinity is invalid.

Kinds and diagnostics
---------------------

``Angle`` and ``SolidAngle`` distinguish roots of radians and squared
radians. ``Probability`` accepts nonangular dimensionless values in [0, 1],
including percentages. Dimensional analysis alone cannot separate energy
from torque. Use ``tag_kind(energy, label="work")`` with
``Energy[Kind("work")]``. Tags are explicit declarations on a copy.
Reapply them after arithmetic or conversion.

Catch ``TypedUnitError`` for validation errors. The ``name`` attribute
identifies the failing argument or result. The ``details`` dictionary
includes the conflicting axis and source for shared shapes, or the count
and up to three failing indices and values for elementwise constraints.
The low-level ``Length.check(value)`` retains its AssertionError contract.

Records
-------

.. code-block:: python

   from dataclasses import dataclass
   from pydantic import BaseModel
   from TypedUnit import Length, Positive, validate_dataclass, pydantic_field

   @dataclass
   class Particle:
       radius: Length[Positive]
       __post_init__ = validate_dataclass

   class ParticleModel(BaseModel):
       radius: pydantic_field(Length[Positive], name="radius")

Standard dataclasses share symbolic axes across fields. Pydantic v2 checks
existing Python quantities per field. JSON parsing and serialization require
application-specific unit conventions.

Static checks and benchmarks
-----------------------------

Install the ``typing`` extra. Common registry attributes and physical types
have stubs. For dynamic constraints use standard ``Annotated[Length, Shape("N")]``
when a checker rejects expressions in subscripts. The optional mypy plugin
infers named dimensions for multiplication and division. Enable it with
``plugins = TypedUnit.mypy_plugin`` in the mypy configuration. Bare Pint
operations, custom units, value-dependent conversions and validation inside
normalized function bodies have limited static inference. Runtime checks
remain necessary.

From the checkout run ``python typechecks/check.py`` and
``PYTHONPATH=. python benchmarks/run.py``. The latter reports best-of-three
timings and peak traced allocations for each case. The import measurement
includes interpreter startup and tracks memory only in the parent process.
