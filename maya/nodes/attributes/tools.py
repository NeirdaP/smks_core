from typing import Any

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.maya.maya_exceptions import LockedMayaAttributeError
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.lock import unlock_attr, lock_attr
from smks_core.python.object_types import check_type


def validate_attribute(attribute: str):
    """
    Make sure that given attribute can be reset.
    Args:
        attribute: Full attribute name.

    Raises:
        LockedMayaAttributeError: if attribute is locked.
    """
    for flag in ('lock',):
        info = cmds.getAttr(attribute, **{flag: True})
        if cmds.getAttr(attribute, **{flag: True}):
            raise LockedMayaAttributeError(f'{attribute} is locked.')


def is_attribute(attribute: str) -> bool:
    return '.' in attribute


def is_multi_attribute(attribute: str):
    check_attribute(attribute)
    return cmds.addAttr(attribute, q=True, multi=True)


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


def check_attribute(attribute: str):
    if not is_attribute(attribute):
        raise AttributeError(f'Expected an attribute containing a ".", got: '
                             f'"{attribute}".')
    if not cmds.objExists(attribute):
        raise AttributeError(f'Attribute: "{attribute}" does not exist.')


def validate_model_attribute(model_attribute: CustomAttribute):
    """
    Args:
        model_attribute: model_attribute to validate.

    Raises:
        TypeError: if model_attribute is not of type CustomAttribute
    """
    check_type(model_attribute, CustomAttribute, 'model_attribute')
