from maya import cmds

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.maya_naming_convention import \
    MayaNamingConvention
from smks_core.src.smks_utils.linguistics.naming_conventions import SideName
from smks_core.src.maya.nodes.enums import MayaNode


def create_node(
        item_type: MayaNode,
        core_name: str,
        side: SideName=None,
        extra_part=None,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION) -> str:
    node_name = naming_convention.get_name(core_name, item_type, side=side,
                                           extra_part=extra_part)
    return cmds.createNode(item_type.value, name=node_name)
