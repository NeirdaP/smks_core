from maya import cmds

from smks_core.maya.maya_exceptions import LockedMayaAttributeError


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
