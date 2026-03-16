from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.projects.CCXI.patches.beau import patch_beau
from maya_tools.src.lib.py_tools.projects.JOBS.generic import (patch_generic,
                                                               patch_dog001)

PROJECT_PATCHES = {
    'JOBS': {'generic02': patch_generic,
             'dog001': patch_dog001},
    'CCXI': {'beau': patch_beau,}}


def get_asset_patch_function(project, asset):
    LOGGER.info('Getting asset_patch_function...')
    LOGGER.info(f'project: {project}')
    LOGGER.info(f'asset: {asset}')
    asset_patches = PROJECT_PATCHES.get(project, {})
    return asset_patches.get(asset)
