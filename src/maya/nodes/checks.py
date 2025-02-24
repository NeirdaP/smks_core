from typing import List

from maya import cmds

from smks_core.src.logging import LOGGER
from smks_core.src.maya.exceptions import MayaNodeTypeError
from smks_core.src.maya.nodes.dg.enums import MayaDgType


def check_maya_type(node: str, expected_node_types: List[MayaDgType]):
    """
    Args:
        node: Maya node name
        expected_node_types: list of expected Maya node rigging.

    Raises:
        MayaNodeTypeError: if node is not of node_type
    """
    node_type = cmds.objectType(f'{node}')
    LOGGER.info(f'node: {node} (object_type: {node_type})')
    if node_type not in expected_node_types:
        raise MayaNodeTypeError(f'Expected {expected_node_types}, got: '
                                f'{node} of type: {node_type}.')
