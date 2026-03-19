# Standard Libraries
from typing import Callable, Optional

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Projects
from smks_core.src.projects.CCXI.patches.beau import patch_beau

# MayaTools
from maya_tools.src.lib.py_tools.projects.JOBS.generic import (patch_generic,
                                                               patch_dog001)

PROJECT_PATCH_DICT = {
    'JOBS': {'generic02': patch_generic,
             'dog001': patch_dog001},
    'CCXI': {'beau': patch_beau,}}


def get_asset_patch_function(project: str, asset: str) -> Optional[Callable]:
    LOGGER.debug(f'Looking for asset patch functions ({project=} {asset=})...')
    asset_patch_dict = PROJECT_PATCH_DICT.get(project, {})
    if not asset_patch_dict:
        return None

    asset_patch = asset_patch_dict.get(asset)
    LOGGER.debug(f'\t{asset_patch=}')
    return asset_patch
