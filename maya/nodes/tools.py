from maya import cmds
import pymel.core as pm
from pymel.core.nodetypes import Transform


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