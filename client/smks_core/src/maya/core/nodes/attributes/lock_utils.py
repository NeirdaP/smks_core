# Standard Libraries
from collections import OrderedDict

# Maya
from maya import cmds

# Pymel
from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Local Relative Imports
from .constants import XFORM_ATTRIBUTES


def ensure_attribute_is_unlocked(attr: str) -> bool:
    """
    Make sure that node is unlocked and return its previous lock_state for
    later relock action.
    Args:
        attr: attribute to unlock and get lock_state from.

    Returns:
        Initial lock state
    """
    lock_state = cmds.getAttr(attr, lock=True)
    if lock_state:
        cmds.setAttr(attr, lock=False)
    return lock_state


def restore_attribute_lock_state(attr: str, lock_state: bool):
    if lock_state:
        cmds.lockNode(attr, lock=lock_state)


def ensure_attrs_are_unlocked(attrs: list[str]) -> dict[str, bool]:
    attr_lock_states = OrderedDict()
    for attr in attrs:
        attr_lock_states[attr] = ensure_attribute_is_unlocked(attr)
    return attr_lock_states


def restore_attrs_lock_state(attr_lock_states: dict[str, bool]):
    for attr, lock_state in attr_lock_states.items():
        restore_attribute_lock_state(attr, lock_state)


def lock_attributes(attributes: list[str] | tuple[str, ...], lock=True,
                    keyable=False,
                    channel_box=True):
    """Lock Attributes."""
    if not attributes:
        raise NameError("No attribute given.")
    for attribute in attributes:
        if not cmds.objExists(attribute):
            raise NameError(f"attribute {attribute} doesn't exist")

        LOGGER.debug(f"Locking attribute '{attribute}' (lock={lock}, "
                     f"keyable={keyable}, channelBox={channel_box})")
        cmds.setAttr(attribute, lock=lock, keyable=keyable,
                     channelBox=channel_box)


def lock_item_xforms(item: str):
    xform_attrs = list(XFORM_ATTRIBUTES)
    xform_attrs.append('v')
    lock_attributes([f'{item}.{a}' for a in xform_attrs], lock=True)


def lock_xform_attributes(transform):
    """
    lock transform attributes
    Args:
        transform:

    Returns:

    """
    for attr in XFORM_ATTRIBUTES:
        pm.setAttr(f'{transform}.{attr}', cb=True, keyable=False)


def unlock_item_xforms(item):
    xform_attrs = list(XFORM_ATTRIBUTES)
    xform_attrs.append('v')
    lock_attributes([f'{item}.{a}' for a in xform_attrs], lock=False)


def unlock_attr(attribute) -> bool:
    """
    Unlock an attribute if is it locked and return its initial lock state.
    Args:
        attribute: attribute to unlock (only if locked.) and get lock state
        from.

    Returns:
        lock state boolean of attribute.
    """
    lock = cmds.getAttr(attribute, lock=True)
    if lock:
        cmds.setAttr(attribute, lock=False)
    return lock


def lock_attr(attribute, lock: bool):
    """
    Lock attribute, if lock is True.
    Args:
        attribute: attribute to lock.
        lock: boolean lock state
    """
    if lock:
        cmds.setAttr(attribute, lock=True)
