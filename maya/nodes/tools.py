from maya import cmds
import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER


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


def unlock_node(node: str, recursive: bool=True):
    """
    Recursively unlocks all nodes in a hierarchy starting from the root node.
    Args:
        node:
        recursive:

    Returns:

    """
    cmds.lockNode(node, lock=False)
    if recursive:
        for child in cmds.listRelatives(node, children=True) or []:
            unlock_node(child)


def object_exists(attribute: str) -> bool:
    try:
        return cmds.objExists(attribute) or False
    except RuntimeError as e:
        LOGGER.warning(str(e))
        return False
