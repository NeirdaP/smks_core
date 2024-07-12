from smks_core.logging import LOGGER
import pymel.core as pm


def connect_attributes(source_attribute, destination_attribute,
                       force: bool=True, lock: bool=False):
    """
    Connect source_attribute to destination_attribute
    Args:
        source_attribute:
        destination_attribute:
        force: Forces the connection. If the destination is already connected,
        the old connection is broken and the new one made.
        lock: If the argument is true, the destination attribute is locked
        after making the connection. If the argument is false, the connection
        is unlocked before making the connection.

    Returns:

    """
    LOGGER.info(f'Connecting {source_attribute} -> {destination_attribute} ('
                f'force={force}, lock={lock})')
    source_attribute.set(lock=False)
    destination_attribute.set(lock=False)
    pm.connectAttr(source_attribute, destination_attribute, force=force,
                   lock=lock)
