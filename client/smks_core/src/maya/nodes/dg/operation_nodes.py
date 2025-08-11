from pymel.core.nodetypes import AddDoubleLinear

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.python.maths.scalars.operations.enums import Operation


def get_node_type_from_operation(operation: Operation) -> MayaDgType:
    if operation is Operation.ADD:
        return MayaDgType.ADD_DOUBLE_LINEAR
    elif operation is operation.MULT:
        return MayaDgType.MULT_DOUBLE_LINEAR
    raise RuntimeError(f'Unexpected operation: {operation}.')


def create_add_double_linear(
        core_name: str,
        side: SideName=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> AddDoubleLinear:
    """
    Create and return a new addDoubleLinear dg node
    Args:
        core_name: core name used with the naming convention.
        side: side used with the naming convention.
        naming_convention: naming convention used to compute the name.

    Returns:
        new addDoubleLinear node pymel instance
    """
    item_type = MayaDgType.ADD_DOUBLE_LINEAR
    name = naming_convention.get_name(core_name=core_name, item_type=item_type,
                                      side=side)
    new_node = dg_node(item_type, name=name)
    return new_node
