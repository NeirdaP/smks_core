from collections import OrderedDict
from typing import List, Dict
import maya.mel
from maya import cmds
import pymel.core as pm
from pymel import core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.exceptions import MayaNodeTypeError
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.attributes.tools import validate_model_attribute
from smks_core.python.object_types import check_type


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


def add_model_attribute(item_name: str,
                        attribute: CustomAttribute) -> Attribute:
    """
    Add a new attribute to item and set its default value.
    Args:
        item_name:
        attribute:

    Returns:
        newly created Pymel attribute.
    """
    validate_model_attribute(attribute)
    lock_state = ensure_node_is_unlocked(item_name)
    attr_type = attribute.attribute_type
    assert attr_type, f'Expected an attr_type, got: {attr_type}.'
    attr_name = str(attribute)
    kwargs = attribute.get_kwargs()
    keyable = kwargs.get('keyable')
    pymel_item = PyNode(item_name)
    new_attr = add_attr(pymel_item, attr_type, attr_name, **kwargs)
    keyable_post = pm.addAttr(new_attr, q=True, keyable=True)

    if keyable and keyable_post != keyable:
        raise ValueError(f'Expected keyable: {keyable}, got: {keyable_post}.')

    # apply lock state (default is False)
    new_attr.set(lock=attribute.lock)

    restore_node_lock_state(item_name, lock_state)

    return new_attr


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
