Installation
============

.. code-block:: console

   $ python -m pip install TypedUnit

TypedUnit supports Python 3.10 and newer. Pydantic is optional; install it
with the ``models`` extra. Standard dataclasses need no extra dependencies.

For a development checkout:

.. code-block:: console

   $ git clone https://github.com/MartinPdeS/TypedUnit.git
   $ cd TypedUnit
   $ python -m pip install -e ".[testing,documentation]"
   $ pytest

The package exposes one package registry, :data:`TypedUnit.ureg`.
Use it when creating quantities so dimensional checks remain consistent.
