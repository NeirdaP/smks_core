import os
from smks_core.src.logging.singletons import LOGGER
import maya.cmds


def assign_proper_map():
    logger = LOGGER.getLogger('maya_tools.maps')

    # Get current asset
    current_asset = get_scene_info('asset')
    logger.debug('current_asset: {}'.format(current_asset))

    path = os.path.join(
        'P:', os.path.sep, 'KABARET_PROJECTS', 'Krema', 'WORK', 'banks',
        'Bank', 'CHARS', current_asset, 'shad_render', 'maps', 'color.jpg')
    maya.cmds.setAttr('body_color_file.fileTextureName', path, type='string')
