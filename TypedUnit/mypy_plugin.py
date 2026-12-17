"""Optional dimension inference for binary operations on known physical types."""

from mypy.nodes import TypeInfo
from mypy.plugin import MethodContext, Plugin
from mypy.types import Instance, get_proper_type
from . import units


class DimensionPlugin(Plugin):
    """Infer named result dimensions for multiplication and division."""

    def get_method_hook(self, fullname):
        """Specialize only operators on TypedUnit quantity views."""
        if not fullname.startswith("TypedUnit.units.") or not fullname.endswith(
            (".__mul__", ".__truediv__")
        ):
            return None

        def infer(context: MethodContext):
            left = get_proper_type(context.type)
            right = get_proper_type(context.arg_types[0][0])
            if not isinstance(left, Instance) or not isinstance(right, Instance):
                return context.default_return_type
            if not all(item.type.fullname.startswith("TypedUnit.units.") for item in (left, right)):
                return context.default_return_type
            operands = [getattr(units, item.type.name, None) for item in (left, right)]
            if not all(getattr(item, "_expected_dim", None) for item in operands):
                return context.default_return_type
            first, second = operands
            result = first * second if fullname.endswith("__mul__") else first / second
            dimensions = units.ureg.get_dimensionality(result._expected_dim)
            if not dimensions:
                return context.default_return_type
            for name in units.__all__:
                expected = getattr(getattr(units, name), "_expected_dim", None)
                if expected and units.ureg.get_dimensionality(expected) == dimensions:
                    symbol = self.lookup_fully_qualified("TypedUnit.units." + name)
                    if symbol and isinstance(symbol.node, TypeInfo):
                        return Instance(symbol.node, [])
            return context.default_return_type

        return infer


def plugin(version: str) -> type[Plugin]:
    """Load the optional mypy plugin."""
    return DimensionPlugin
