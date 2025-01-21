from typing import List

from maya import cmds
import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.exceptions import MayaNodeTypeError
from smks_core.maya.nodes.enums import MayaNodeType


def check_maya_type(node: str, expected_node_types: List[MayaNodeType]):
    """
    Args:
        node:
        expected_node_types:

    Raises:
        MayaNodeTypeError: if node is not of node_type
    """
    node_type = cmds.objectType(f'{node}')
    LOGGER.info(f'node: {node} (object_type: {node_type})')
    if node_type not in expected_node_types:
        raise MayaNodeTypeError(f'Expected {expected_node_types}, got: '
                                f'{node} of type: {node_type}.')


def check_maya_geometry(node: str):
    """
    Args:
        node:

    Raises:
        MayaNodeTypeError: if node is not a geometry transform.
    """
    allowed_transform_types = (MayaNodeType.TRANSFORM, MayaNodeType.JOINT)
    check_maya_type(node, allowed_transform_types)
    shapes = cmds.listRelatives(node, shapes=True, c=True)
    if not shapes:
        raise MayaNodeTypeError(f'node {node} has not shape and cannot be a '
                                f'geometry.')


def ensure_node_is_unlocked(node: str) -> bool:
    """
    Make sure that node is unlocked and return its previous lock_state for
    later relock action.
    Args:
        node: node to unlock and get lock_state from.

    Returns:
        Initial lock state
    """
    lock_state = cmds.lockNode(node, query=True, lock=True)[0]
    if lock_state:
        cmds.lockNode(node, lock=False)
    return lock_state


def restore_lock_state(node: str, lock_state: bool):
    if lock_state:
        cmds.lockNode(node, lock=lock_state)


def is_null(item: Transform):
    """

    Args:
        item:

    Returns:

    Raises:
        AssertionError: if item is not of type Transform.
        AssertionError: if item has shape relatives.

    """
    assert isinstance(item, pm.nt.Transform)
    item_shapes = item.getShapes()
    assert not item_shapes, (f'Expected a shapeless null, got: {item}, '
                             f'with shapes: {item_shapes}.')