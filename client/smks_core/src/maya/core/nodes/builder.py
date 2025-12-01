from maya import cmds

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.core.nodes.dag.enums import RigDagType
from smks_core.src.maya.core.nodes.rigging.tools import get_transform_type
from smks_core.src.smks_utils.linguistics.naming_conventions import SideName
from smks_core.src.maya.core.nodes.enums import MayaNode


def get_maya_item_type(item_type: MayaNode | RigDagType):
    """
    Function that converts custom item_type (MayaNode, RigDagType) into a maya
    compatible node type string ('transform', 'joint').
    """
    if isinstance(item_type, RigDagType):
        item_type = get_transform_type(item_type)
    return item_type.value


def create_node(
        item_type: MayaNode | RigDagType,
        core_name: str,
        side: SideName=None,
        extra_part=None,
        parent=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) \
        -> str:
    node_name = naming_convention.get_name(core_name, item_type, side=side,
                                           extra_part=extra_part)
    
    
    maya_item_type = get_maya_item_type(item_type)
    return cmds.createNode(maya_item_type, name=node_name, parent=parent)
