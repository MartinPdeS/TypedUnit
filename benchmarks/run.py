"""Measure fresh imports, decorated calls, and large array conversions."""

import subprocess
import sys
import timeit
import tracemalloc
import numpy as np
import TypedUnit as units


@units.validate_units
def consume(value: units.Length[units.Scalar, units.Positive]):
    """Exercise a checked scalar call."""


scalar = 500 * units.ureg.nm
vector = np.ones(1_000_000) * units.ureg.mm
cases = [
    ("fresh import", "subprocess.run([sys.executable, '-c', 'import TypedUnit'], check=True)", 1),
    ("scalar", "consume(scalar)", 10000),
    (
        "validate then convert",
        "units.validate_quantity(vector, unit='meter', name='x'); vector.to('meter').magnitude",
        20,
    ),
]
if hasattr(units, "to_magnitude"):
    cases.append(("single conversion", "units.to_magnitude(vector, unit='meter', name='x')", 20))
for label, statement, count in cases:
    timer = timeit.Timer(statement, globals=globals())
    seconds = min(timer.repeat(repeat=3, number=count)) / count
    tracemalloc.start()
    timer.timeit(number=1)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"{label} {seconds:.4g} s/call, {peak} peak traced bytes (parent)")
