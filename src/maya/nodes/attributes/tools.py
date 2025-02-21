from typing import Any

from maya import cmds
from pymel import core as pm
from pymel.core import Attribute

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.checks import (check_attribute)
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.nodes.attributes.lock import unlock_attr, lock_attr
from smks_core.src.maya.nodes.tools import (ensure_node_is_unlocked,
                                            restore_node_lock_state)
from smks_core.src.python.object_types import check_type


def delete_attr(attribute: str) -> bool:
    """

    Args:
        attribute:

    Returns:

    """
    check_attribute(attribute)

    node = attribute.split('.')[0]
    node_lock = cmds.lockNode(node, q=True, lock=True)[0]
    cmds.lockNode(node, lock=False)
    cmds.setAttr(attribute, lock=False)

    cmds.deleteAttr(attribute)
    if cmds.objExists(attribute):
        LOGGER.warning(f'attribute: {attribute} still exists.')
        raise AttributeError(f'Unable to delete attribute: {attribute}.')
    if node_lock:
        cmds.lockNode(node, lock=node_lock)
    return True


def disconnect_potentially_locked_attrs(source, destination):
    """
    Allows to disconnect attributes, wether they are locked, or not,
    by unlocking them then sets their lock state back the way they were.
    Args:
        source:
        destination:

    Returns:

    """
    source_lock = unlock_attr(source)
    destination_lock = unlock_attr(destination)

    cmds.disconnectAttr(source, destination)

    lock_attr(source, source_lock)
    lock_attr(destination, destination_lock)


def set_potentially_locked_attribute(attribute: str, value: Any):
    """
    Allows to set an attribute's value, whether it is locked, or not,
    by unlocking them then sets their lock state back the way they were.
    Args:
        attribute:
        value:

    Returns:

    """
    lock = unlock_attr(attribute)
    cmds.setAttr(attribute, value)
    lock_attr(attribute, lock)


def validate_model_attribute(model_attribute: CustomAttribute):
    """
    Args:
        model_attribute: model_attribute to validate.

    Raises:
        TypeError: if model_attribute is not of type CustomAttribute
    """
    check_type(model_attribute, CustomAttribute, 'model_attribute')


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
    pymel_item = pm.PyNode(item_name)
    new_attr = add_attr(pymel_item, attr_type, attr_name, **kwargs)
    keyable_post = pm.addAttr(new_attr, q=True, keyable=True)

    if keyable and keyable_post != keyable:
        raise ValueError(f'Expected keyable: {keyable}, got: {keyable_post}.')

    # apply lock state (default is False)
    new_attr.set(lock=attribute.lock)

    restore_node_lock_state(item_name, lock_state)

    return new_attr


def reorder_enum_attr(node, attr, new_enum_order):
    full_attr = f"{node}.{attr}"

    # Get existing connections
    connections = cmds.listConnections(full_attr, plugs=True,
                                       connections=True) or []

    # Get existing value
    current_value = cmds.getAttr(full_attr)

    # Delete existing attribute
    cmds.deleteAttr(full_attr)

    # Create new enum attribute
    cmds.addAttr(node, ln=attr, at="enum", en=":".join(new_enum_order),
                 k=True)

    # Restore previous value (matching index)
    if current_value < len(new_enum_order):
        cmds.setAttr(full_attr, current_value)

    # Restore previous connections
    for i in range(0, len(connections), 2):
        src, dest = connections[i], connections[i + 1]
        try:
            cmds.connectAttr(src, dest)
        except:
            pass  # In case of broken connections
