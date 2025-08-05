import os
from pathlib import Path
from typing import Union

from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.exceptions.limbs.root import InvalidPathError


def set_maya_to_limbs_mode():
    """
    Disable Maya selection of all rigging except for nurbsSurface
    """
    cmds.selectType(allObjects=False)
    cmds.selectType(joint=True)


def set_maya_to_guides_mode():
    """
    Disable Maya selection of all rigging except for nurbsSurface
    """
    cmds.selectType(allObjects=False)
    cmds.selectType(nurbsSurface=True)


def set_maya_to_animation_mode():
    """
    Disable Maya selection of all rigging except for nurbsCurves
    """
    cmds.selectType(allObjects=False)
    cmds.selectType(nurbsCurve=True)


def hide(*args, **kwargs):
    LOGGER.info(f'args: {args}')
    LOGGER.info(f'kwargs: {kwargs}')
    LOGGER.info(f'Hiding {args} {kwargs}...')
    cmds.hide(*args, **kwargs)


def show_hidden(*args, **kwargs):
    LOGGER.info(f'args: {args}')
    LOGGER.info(f'kwargs: {kwargs}')
    LOGGER.info(f'Showing {args} {kwargs}...')
    cmds.showHidden(*args, **kwargs)


def validate_asset_root_directory(asset_data_directory: Union[str, Path]):
    asset_data_directory_str = str(asset_data_directory)
    if not os.path.exists(asset_data_directory_str):
        raise InvalidPathError(f'Expected an existing path, got: '
                               f'{asset_data_directory_str}.')
    if not os.path.isdir(asset_data_directory_str):
        raise InvalidPathError(f'Expected a valid directory, got: '
                               f'{asset_data_directory_str}.')
