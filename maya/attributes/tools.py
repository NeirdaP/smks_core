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
