from smks_core.logging import LOGGER
import pymel.core as pm


def connect_attributes(
        source_attribute, destination_attribute, force=True, lock=False):
    """
    Connect source_attribute to destination_attribute
    :param source_attribute:
    :type source_attribute:
    :param destination_attribute:
    :type destination_attribute:
    :param force: Forces the connection. If the destination is already
    connected, the old connection is broken and the new one made.
    :type force: bool
    :param lock: If the argument is true, the destination attribute is locked
    after making the connection. If the argument is false, the connection is
    unlocked before making the connection.
    :type lock: bool
    :return:
    :rtype:
    """
    try:
        LOGGER.info('Connecting {} -> {} (force={}, lock={})'.format(
            source_attribute, destination_attribute, force, lock))
        if lock is False:
            source_attribute.set(lock=lock)
            destination_attribute.set(lock=lock)
        pm.connectAttr(
            source_attribute, destination_attribute, force=force, lock=lock)
    except Exception as e:
        # if force_locked == -1:
        #     LOGGER.warning(str(e))
        #     LOGGER.info('Connection will be ignored.')
        #     pass
        # if force == 1:
        #     LOGGER.warning(str(e))
        #     LOGGER.info('Connection will be forced.')
        #     pm.connectAttr(source_attribute, destination_attribute, force=force)
        # else:
        #     raise e
        raise e
