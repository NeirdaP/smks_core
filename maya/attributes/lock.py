from pymel import core as pm

from smks_core.logging import LOGGER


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
