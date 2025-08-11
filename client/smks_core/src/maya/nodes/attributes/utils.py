# Standard Libraries
from typing import Any

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import Attribute

# Core - Logging
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER

# Core - Maya - Attributes
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.nodes.attributes.checks import check_attribute
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.lock import unlock_attr, lock_attr

from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.utils import (ensure_node_is_unlocked,
                                            restore_node_lock_state)

# Core - Python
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
    LOGGER.info(f'attribute: {attribute}')
    validate_model_attribute(attribute)
    lock_state = ensure_node_is_unlocked(item_name)
    attr_type = attribute.attribute_type
    assert attr_type, f'Expected an attr_type, got: {attr_type}.'
    attr_name = str(attribute)
    kwargs = attribute.get_kwargs()
    channel_box = attribute.channel_box
    keyable = kwargs.get('keyable')
    pymel_item = pm.PyNode(item_name)
    new_attr = add_attr(pymel_item, attr_type, attr_name, **kwargs)
    keyable_post = pm.addAttr(new_attr, q=True, keyable=True)
    LOGGER.info(f'keyable: {keyable}')
    LOGGER.info(f'keyable_post: {keyable_post}')

    if keyable and keyable_post != keyable:
        raise ValueError(f'Expected keyable: {keyable}, got: {keyable_post}.')

    # apply lock state (default is False)
    new_attr.set(lock=attribute.lock)

    if channel_box and not keyable:
        new_attr.set(e=True, channelBox=attribute.channel_box)
    elif channel_box and keyable:
        pm.setAttr(new_attr, k=True)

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


def set_attr(attribute, input):
    """
    Depending on the input arguments type, either set attribute to the given
    value, or connect it with the given input attribute.
    """
    single_value = ('double', 'float', 'doubleLinear')
    triple_value = ('double3', 'float3')

    LOGGER.debug(f'attribute: {attribute}')
    LOGGER.debug(f'input is of type {type(input)}')
    if type(input) is pm.general.Attribute:
        LOGGER.debug(f'{SPACE}Connecting it')

        in_type = input.type()
        at_type = attribute.type()
        if in_type in single_value and at_type in single_value:
            pm.connectAttr(input, attribute)
        elif in_type in triple_value and at_type in triple_value:
            pm.connectAttr(input, attribute)
        else:
            if in_type in triple_value and at_type in single_value:
                pm.connectAttr(input.children()[0], attribute)
            elif at_type in triple_value and in_type in single_value:
                pm.connectAttr(input, attribute.children()[0])
            else:
                raise TypeError(f'input type ({in_type}) and attribute type '
                                f'({at_type}) do not match')

    elif type(input) in (float, int):
        if type(attribute) is pm.general.Attribute:
            at_type = attribute.type()
            if at_type in single_value:
                LOGGER.debug(f'{SPACE}Setting it at value: {input}')
                LOGGER.debug(f'pm.setAttr({attribute.name()}, {input})')
                pm.setAttr(attribute, input)
            elif at_type in triple_value:
                sub_attr = attribute.children()[0]
                LOGGER.debug(f'{SPACE}Setting {sub_attr} at value: {input}')
                LOGGER.debug(f'pm.setAttr({sub_attr.name()}, {input})')
                pm.setAttr(sub_attr, input)

    elif type(input) in (list, tuple):
        LOGGER.debug(f'{SPACE}Looking for sub_type...')
        settable = True
        connectable = True
        for _ in input:
            if type(_) not in (float, int):
                settable = False
            if type(_) is not pm.general.Attribute:
                connectable = False
        LOGGER.debug(f'{SPACE * 2}settable: {settable}')
        LOGGER.debug(f'{SPACE * 2}connectable: {connectable}')

        if settable:
            pm.setAttr(attribute, input)
        if connectable:
            pm.connectAttr(input, attribute)


def connect_mult(input1, input2, name, operation=1):
    """
    Create a multiplyDivide node,
    If operation is set to 1 (Default), set to Multiply mode and connect given
    arguments so that:
        output = input1 * input 2

    If operation is set to 2, set to Divide mode and connect given
    arguments so that:
        output = input1 / input 2

    If operation is set to 3, set to Power mode and connect given
    arguments so that:
        output = input1 ^ input 2
    Args:
        input1:
        input2:
        name:
        operation:

    Returns:

    """
    mult = pm.createNode(MayaDgType.MULTIPLY_DIVIDE.value, n=name)
    mult.operation.set(operation)
    set_attr(attribute=mult.input1, input=input1)
    set_attr(attribute=mult.input2, input=input2)
    return mult.output


def get_auto_orient_weight_attr(attr_holder, ln, dv=0):
    attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0, max_value=1,
                            dv=dv, keyable=True)
    blend_attr = add_model_attribute(f'{attr_holder}', attr_model)
    return blend_attr
