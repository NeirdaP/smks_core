from smks_core.utils.python import logging_tools
import maya.cmds


LOGGER = logging_tools.get_smks_core_logger()
SPACE = ' ' * 4
XFORM_ATTRIBUTES = [c + a for c in 'trs' for a in 'xyz']


def delete_object_from_pattern(prefix='', suffix=''):
    '''
    Delete every item that matches the given pattern
    '''
    logger = LOGGER.getLogger("smks_core.maya")

    pattern = '{}*{}'.format(prefix, suffix)

    logger.info('Searching for items from pattern: "{}"...'.format(pattern))
    items_from_pattern = maya.cmds.ls(pattern)

    if not items_from_pattern:
        logger.warning(
            '{}No item could be found from pattern "{}"'
            .format(SPACE, pattern))
        return 0

    amount = len(items_from_pattern)
    logger.info('{}Found {} objects to delete:'.format(SPACE, amount))
    for item in items_from_pattern:
        logger.info('{}- {}'.format(SPACE * 2, item))
    logger.info('{}Deleting objects...'.format(SPACE))
    maya.cmds.delete(items_from_pattern)
    logger.info(
        '{}Deleted {} objects from pattern "{}"'
        .format(SPACE, amount, pattern))
    return


def lock_object_from_pattern(name_pattern):
    '''
    lock every transform named '*_null' in the current scene
    '''
    logger = LOGGER.getLogger("smks_core.maya")

    logger.debug("Getting '{}' from current scene...".format(name_pattern))

    objects_to_lock = maya.cmds.ls(name_pattern, sn=True)

    if not objects_to_lock:
        logger.info(
            "No item called '{}'' could be found, to be locked, in the scene."
            .format(name_pattern))
        return

    logger.debug('objects_to_lock:')
    for null in objects_to_lock:
        logger.debug('{}- {}'.format(SPACE, null))

        for attribute in XFORM_ATTRIBUTES:
            null_attribute = '.'.join(null, attribute)

            logger.debug('locking {}...'.format(null_attribute))
            maya.cmds.setAttr(null_attribute, lock=True)
    logger.info(
        "Successfully locked every item from pattern '{}' in the scene."
        .format(name_pattern))
