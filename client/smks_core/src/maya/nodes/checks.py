from typing import List

from smks_core.src.maya.exceptions import MayaNodeTypeError
from smks_core.src.maya.nodes.enums import MayaNode
from smks_core.src.maya.nodes.node_types import get_maya_type


def check_maya_type(node: str,
                    expected_node_types: List[MayaNode]=None):
    """
    Args:
        node: Maya node name
        expected_node_types: list of expected Maya node rigging.

    Returns:
        True

    Raises:
        MayaNodeTypeError: if node is not of node_type
    """
    if expected_node_types is None:
        expected_node_types = [MayaNode]

    maya_type = get_maya_type(node)

    for expected_type in expected_node_types:
        if maya_type is expected_type:
            return True
    raise MayaNodeTypeError(f'Expected {expected_node_types}, got: {node} of '
                            f'type: {maya_type}.')
