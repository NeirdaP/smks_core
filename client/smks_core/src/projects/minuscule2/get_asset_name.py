import os
import debug_lib as dg
import maya.cmds as cmds

def get_asset_name():
    '''
    get_asset_name from scene name
    '''
    debug = 0

    LOGGER.info(1, debug, 'Getting asset_name...')

    scene_name = cmds.file(q=True, sn=True)
    path, name = os.path.split(scene_name)
    base, ext = os.path.splitext(name)
    dirty_asset_name = base.rsplit('_', 1)[0]
    asset_name = dirty_asset_name.rsplit('=', 1)[-1]

    LOGGER.info(1, debug, 'asset_name: %s' % asset_name)
    
    return asset_name