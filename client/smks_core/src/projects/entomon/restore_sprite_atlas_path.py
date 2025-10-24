import maya.cmds
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER


def run():
    logger = LOGGER.getLogger('|')
    logger.setLevel(LOGGER.INFO)

    file_nodes = maya.cmds.ls(type='file')
    logger.debug(file_nodes)

    logger.debug("file_nodes ({}):".format(len(file_nodes)))
    for file_node in file_nodes:
        logger.debug('{}{}'.format(SPACE, file_node))
        attr_name = '.'.join((file_node, 'sprite_atlas_path'))
        if maya.cmds.objExists(attr_name):
            path = maya.cmds.getAttr(attr_name)
            logger.debug('{}{}'.format(SPACE * 2, path))

            maya.cmds.setAttr(
                '.'.join((file_node, 'fileTextureName')), path, type='string')
