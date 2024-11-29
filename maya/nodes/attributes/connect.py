from pymel.core import Attribute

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


def connect_attr(source_attr: Attribute, destination_attr: Attribute):
    """
    Perform a maya connectAttr function even though the destination
    attribute's lock state is True
    Args:
        source_attr:
        destination_attr:
    """
    lock = destination_attr.get(lock=True)
    if lock:
        LOGGER.info(f'Unlocking destination_attr: {destination_attr} for '
                    'connection...')
        destination_attr.set(lock=False)
    pm.connectAttr(source_attr, destination_attr)
    if lock:
        LOGGER.info(f'Re-locking destination_attr: {destination_attr}.')
        destination_attr.set(lock=lock)
