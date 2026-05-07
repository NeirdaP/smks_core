import os
import maya.cmds as cmds

from smks_core.src.smks_utils.logging import LOGGER, get_


def get_asset_name():
    """
    Returns:
        asset_name from scene name
    """
    debug = 0

    LOGGER.info(f'{get_(1)}Getting asset_name...')

    scene_name = cmds.file(q=True, sn=True)
    path, name = os.path.split(scene_name)
    base, ext = os.path.splitext(name)
    dirty_asset_name = base.rsplit('_', 1)[0]
    asset_name = dirty_asset_name.rsplit('=', 1)[-1]

    LOGGER.info(f'{get_(1)}asset_name: %s' % asset_name)
    
    return asset_name
