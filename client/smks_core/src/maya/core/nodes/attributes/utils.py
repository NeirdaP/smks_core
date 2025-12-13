# Standard Libraries
from typing import Any

# Maya
from maya import cmds

# Pymel
from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.python import check_type

# Local
from .checks import check_attribute, _check_kwargs
from .custom_attribute import CustomAttribute
from .lock import unlock_attr, lock_attr
from .enums import MayaAttrArg
from .get.pymel import get_add_attr_arg_setting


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


def get_attr_kwargs(attr: pm.Attribute, prefix: str=None) -> dict[str, Any]:
    """
    Return the keyword arguments (kwargs) that allow to replicate given Maya
    attribute.
    Args:
        attr: original pymel attribute instance.
        prefix: optional prefix string.

    Returns:
        dict of keyword arguments dict to be used as **kwargs with Maya addAttr

    Raises:
        TypeError: if attr is not of type Attribute.
        ValueError: if both attributeType and dataType have been identified.

    """
    check_type(attr, pm.Attribute, 'attr')
    kwargs = {}
    arg_settings = [MayaAttrArg.LN, MayaAttrArg.NN, MayaAttrArg.AT,
                    MayaAttrArg.DT, MayaAttrArg.EN, MayaAttrArg.KEYABLE,
                    MayaAttrArg.HAS_MIN_VALUE, MayaAttrArg.MIN_VALUE,
                    MayaAttrArg.HAS_MAX_VALUE, MayaAttrArg.MAX_VALUE,
                    MayaAttrArg.DV, MayaAttrArg.PARENT]
    for attr_arg in arg_settings:
        value = get_add_attr_arg_setting(attr, attr_arg, prefix=prefix)
        if value is not None:
            kwargs[str(attr_arg.value)] = value
    _check_kwargs(kwargs)
    return kwargs


def set_attribute(node: str, attribute: str, value: Any):
    try:
        cmds.setAttr(f"{node}.{attribute}", value)
    except RuntimeError:
        cmds.setAttr(f"{node}.{attribute}", *value)


def get_node_notes(node: str, attr: str="notes") -> str:
    try:
        return cmds.getAttr(f"{node}.{attr}")
    except ValueError as e:
        LOGGER.warning(f"{e}")
    return ""
