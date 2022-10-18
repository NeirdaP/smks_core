from smks_core.logging import LOGGER
import pymel.core as pm


def connect_attributes(source_attribute, destination_attribute, force_locked=0):
    """
    Connect source_attribute to destination_attribute
    :param source_attribute:
    :type source_attribute:
    :param destination_attribute:
    :type destination_attribute:
    :param force_locked:
    :type force_locked:
    :return:
    :rtype:
    """
    try:
        pm.connectAttr(destination_attribute, source_attribute)
    except Exception as e:
        if force_locked == -1:
            LOGGER.warning(str(e))
            LOGGER.info(
                'force_locked is set to -1. Locked attribute will be '
                'ignored.')
            pass
        elif force_locked == 1:
            LOGGER.warning(str(e))
            LOGGER.info(
                'force_locked is set to 1. Locked attribute\'s connection '
                'will be forced.')
            pm.connectAttr(destination_attribute, source_attribute, f=True)
        else:
            raise e