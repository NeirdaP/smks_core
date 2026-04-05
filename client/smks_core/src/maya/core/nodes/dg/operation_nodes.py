from pymel.core.nodetypes import AddDoubleLinear

# Core - Utils
from smks_core.src.smks_utils.linguistics import SideName
from smks_core.src.smks_utils.maths import Operation

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)

# Local Imports
from smks_core.src.pymel.core.nodes.dg.utils import dg_node
from .enums import MayaDgType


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
    name = naming_convention.compute_name(core_name=core_name, item_type=item_type,
                                          side=side)
    new_node = dg_node(item_type, name=name)
    return new_node
