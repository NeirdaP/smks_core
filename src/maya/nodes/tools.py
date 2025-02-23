from collections import OrderedDict
from typing import List, Dict, Union

import maya.mel
from maya import cmds

import pymel.core as pm

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.types.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.python.object_types import check_type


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


def restore_node_lock_state(node: str, lock_state: bool):
    if lock_state:
        cmds.lockNode(node, lock=lock_state)


def ensure_nodes_are_unlocked(nodes: List[str]) -> Dict[str, bool]:
    node_lock_states = OrderedDict()
    for node in nodes:
        check_type(node, str)
        node_lock_states[node] = ensure_node_is_unlocked(node)
    return node_lock_states


def restore_node_lock_states(node_lock_states: Dict[str, bool]):
    for node, lock_state in node_lock_states.items():
        check_type(node, str)
        restore_node_lock_state(node, lock_state)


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

def maya_node_exists(attribute: str) -> bool:
    try:
        return cmds.objExists(attribute) or False
    except RuntimeError as e:
        LOGGER.warning(str(e))
        return False


def check_maya_node_name_is_available(node_name: str):
    """
    Function that prevents homonym creation.
    Args:
        node_name:

    Raises:
        NameError: if a node name node_name already exists.
    """
    if maya_node_exists(node_name):
        raise NameError(f'A node named {node_name} already exists.')


def lock_node(item, state):
    if not cmds.objExists(item):
        raise RuntimeError(f'item {item} does not exist.')
    action = '{}lock'.format((1 - state) * 'un')
    node_state = cmds.lockNode(item, q=True)[0]
    if node_state != state:
        cmds.lockNode(item, lock=state)


def lock_nodes(items, state):
    for item in items:
        lock_node(item, state)


def delete_unused_nodes():
    maya.mel.eval('MLdeleteUnused;')
    return 0


def get_multiple_shaped_items(items=None):
    if items is None:
        items = []
    multiple_shaped_items = []
    if not items:
        items = pm.ls(type='transform')
    LOGGER.info(len(items))
    for item in items:
        shapes = item.getShapes()
        if len(shapes) > 1:
            multiple_shaped_items.append(item)

    for item in multiple_shaped_items:
        LOGGER.info(str(item))
    return multiple_shaped_items


def get_maya_type(
        maya_node: str) -> Union[MayaXform, MayaShapeType, MayaDgType]:
    node_type = cmds.objectType(maya_node)
    for enum_type in (MayaXform, MayaShapeType, MayaDgType):
        try:
            return enum_type(node_type)
        except ValueError:
            pass
    raise TypeError(f'Unable to identify type from node: {maya_node}.')
