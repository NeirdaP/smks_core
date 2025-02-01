import os
from smks_core.logging import LOGGER


"""
from pathlib import Path

path_str = "C:/Work/scripts/install_script_packages.py"
path = Path(path_str)
print(f"\tscript_path: {path}")
print(f'path.parts: {path.parts}')
print(f'path.parent: {path.parent}')
print(f'path.name: {path.name}')
print(f'path.stem: {path.stem}')
print(f'path.suffix: {path.suffix}')
"""


def get_project_from_scene():
    """Return project example: P:/KABARET_PROJECTS."""
    project = get_scene_info('project')
    return project


def get_current_project_from_scene_name():
    """
    OBSOLETE - Return the current project from file name.
    """
    current_project = get_project_from_scene()
    if current_project:
        LOGGER.debug("current_project: '{}'".format(current_project))
    else:
        LOGGER.warning("Unable to find current_project from file name. !!")
    return current_project


def get_asset_file_path(asset_name, drive='P:', project='current',
                        asset_type='same', version='VALID'):
    """
    OBSOLETE - Return a typical Kabaret file path from a given asset name.
    """
    if project == 'current':
        project = get_project_from_scene()

    if asset_type == 'same':
        asset_type = get_scene_info('asset_type')

    return os.path.join(drive,
                        os.path.sep,
                        'KABARET_PROJECTS',
                        project,
                        'WORK',
                        'banks',
                        'Bank',
                        asset_type,
                        asset_name,
                        'shad_anim',
                        f'{version}={asset_name}_for_anim.ma')
