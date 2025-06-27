import os
import sys
from pathlib import Path
from typing import List, Tuple, Union

from smks_core.src.logging.singletons import LOGGER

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


def check_paths(check_tuples: List[Tuple[Path, str]]):
    """
    Args:
        check_tuples: List of tuples with (Path, last_directory_name)

    Raises:
        AssertError: if given Paths do not have the corresponding dir name.

    """
    for path, expected in check_tuples:
        assert path.name == expected, (f'Expected a directory named '
                                       f'{expected}, got: {path}.')


def get_path_from_file() -> Path:
    path = Path(__file__)
    return path


def add_paths_to_sys_path(paths: Union[List[Path], Tuple[Path, ...]]):
    for path_to_add in paths:
        if not path_to_add.exists():
            raise RuntimeError(f'Expected an existing path, got: {path_to_add}')
        path_str = os.path.normpath(str(path_to_add))
        if not path_str in sys.path:
            sys.path.append(path_str)
