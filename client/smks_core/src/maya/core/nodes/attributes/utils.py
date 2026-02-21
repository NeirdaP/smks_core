# Standard Libraries
from typing import Any

# Maya
from maya import cmds
import maya.api.OpenMaya as om

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.core.nodes.lock_utils import (restore_node_lock_state,
                                                      ensure_node_is_unlocked)

# Local
from .add import add_attr
from .attribute_types import StringAttr
from .validator_utils import check_attribute
from .new_attribute_settings import NewAttributeSettings
from .lock_utils import unlock_attr, lock_attr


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
    Allows to disconnect attributes, whether they are locked, or not,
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


def validate_model_attribute(model_attribute: NewAttributeSettings):
    """
    Args:
        model_attribute: model_attribute to validate.

    Raises:
        TypeError: if model_attribute is not of type CustomAttribute
    """
    check_type(model_attribute, NewAttributeSettings, 'model_attribute')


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


def add_model_attribute(maya_node: str,
                        attribute: NewAttributeSettings) -> str:
    """
    Add a new attribute to item and set its default value.
    Args:
        maya_node:
        attribute:

    Returns:
        newly created Pymel attribute.
    """
    if not isinstance(attribute, NewAttributeSettings):
        raise TypeError(f"Expected a CustomAttribute, got: {attribute} of "
                        f"type: {type(attribute)}.")

    lock_state = ensure_node_is_unlocked(maya_node)
    new_attr = add_attr(maya_node,
                        attr_type=attribute.attribute_type,
                        ln=attribute.ln,
                        **attribute.get_add_attr_kwargs())
    restore_node_lock_state(maya_node, lock_state)
    return new_attr


def store_data_as_string_attr(maya_node: str, data: str,
                              custom_attribute: StringAttr):
    """
    Add a custom attribute and sets its value, assuming it's a string Attr
    Args:
        maya_node:
        data: string data to store as an attribute value
        custom_attribute: StringAttr instance
    """
    data_attr = f'{maya_node}.{custom_attribute}'
    if not cmds.objExists(data_attr):
        data_attr = add_model_attribute(maya_node, custom_attribute)
    cmds.setAttr(data_attr, str(data), type='string')


def normalize_attribute_name(attribute_settings: NewAttributeSettings):
    if isinstance(attribute_settings, NewAttributeSettings):
        return attribute_settings.ln
    else:
        return str(attribute_settings)


def attribute_exists(plug_string: str):
    """
    Fast attribute existence check using Maya API 2.0
    Supports full plug paths like:
        pCube1.translateX
        pCube1.attr[0]
        pCube1.compound.child
    """

    # if '.' not in attr_name:
    #     return False  # must include object and attribute, like "pCube1.translateX"
    #
    # obj, attr = attr_name.split('.', 1)
    # return cmds.attributeQuery(attr, node=obj, exists=True)
    LOGGER.info(f"{plug_string=}, type: {type(plug_string)}")
    try:
        selection = om.MSelectionList()
        selection.add(plug_string)
        selection.getPlug(0)
        return True
    except (RuntimeError, TypeError):
        return False


def normalize_attribute(attribute: str | NewAttributeSettings) -> str:
    if isinstance(attribute, NewAttributeSettings):
        return attribute.ln

    if isinstance(attribute, str):
        return attribute

    raise TypeError(f"Expected either str or NewAttributeSettings, got: "
                    f"{attribute} of type: {type(attribute)}.")
