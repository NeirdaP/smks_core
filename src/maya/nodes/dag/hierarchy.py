from typing import List

from maya import cmds
from pymel import core as pm

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.tools import (restore_node_lock_states,
                                            ensure_nodes_are_unlocked)
from smks_core.src.python.object_types import check_type


def parent_transforms(child, parent, unlock=False):
    """
    Parent Maya transforms nodes.
    Set unlock to True to unlock the child before parenting nodes.
    :param child: (pm.nt.Transform, pm.nt.Joint)
    :param parent: (pm.nt.Transform, pm.nt.Joint)
    :param unlock: (bool)
    """
    LOGGER.info(f'child: {child}')
    lock = pm.lockNode(child, q=True, lock=True)[0]
    assert isinstance(lock, bool), f'Expected a boolean value, got: {lock}'
    if lock and unlock:
        pm.lockNode(child, lock=False)
    pm.parent(child, parent)
    if lock:
        LOGGER.info(f'lock: {lock}')
        pm.lockNode(child, lock=lock)


def parent_locked_transforms(transforms: List[str]):
    print(f'transforms: {transforms}')
    check_type(transforms, list, 'transforms')
    amount = len(transforms)
    if not amount > 1:
        raise ValueError('Expected at least two transform nodes to parent, '
                         f'got {amount}: {transforms}')
    node_lock_states = ensure_nodes_are_unlocked(transforms)
    print(transforms)
    cmds.parent(transforms)
    restore_node_lock_states(node_lock_states)


def get_hierarchy_depth(transform: str) -> int:
    """
    Get the depth of a transform in the hierarchy by counting how many
    ancestors it has.
    The root node will have a depth of 0.
    """
    depth = 0
    while cmds.listRelatives(transform, fullPath=True, parent=True):
        transform = cmds.listRelatives(transform, fullPath=True,
                                       parent=True)[0]
        depth += 1
    return depth
