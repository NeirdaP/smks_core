from maya import cmds
from pymel import core as pm

from smks_core.logging import LOGGER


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
        cmds.lockNode(attr, lock=False)
    return lock_state


def restore_attribute_lock_state(attr: str, lock_state: bool):
    if lock_state:
        cmds.lockNode(attr, lock=lock_state)


def lock_attributes(attributes, lock=True, keyable=False, channel_box=True):
    """Lock Attributes."""
    if not attributes:
        raise NameError("No attribute given.")
    for attribute in attributes:
        if not pm.objExists(attribute):
            raise NameError(f"attribute {attribute} doesn't exist")

        LOGGER.debug(f"Locking attribute '{attribute}' (lock={lock}, "
                     f"keyable={keyable}, channelBox={channel_box})")
        pm.setAttr(attribute, lock=lock, keyable=keyable,
                   channelBox=channel_box)
