# Standard Libraries
import os
import sys
from pathlib import Path

# Core - Utils
from smks_core.src.smks_utils.files import get_latest_file_path_from_directory
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Core - Logging
from .constants import SKIN_DATA_EXT
from .enums import DataType
from .exceptions import InvalidDirectoryError
from .kabaret.api import retrieve_kabaret_asset_task_data_directory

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


def check_paths(check_tuples: list[tuple[Path, str]]):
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


def add_paths_to_sys_path(paths: list[Path] | tuple[Path, ...]):
    for path_to_add in paths:
        if not path_to_add.exists():
            raise RuntimeError(f'Expected an existing path, got: {path_to_add}')
        path_str = os.path.normpath(str(path_to_add))
        if not path_str in sys.path:
            sys.path.append(path_str)


def _validate_root_data_directory(root_data_directory: Path) -> Path:
    """
    Ensure asset_data_directory is valid:
    - exists
    - is a directory and not a file path
    - ends with PYMONK_DATA_DIR
    Args:
        root_data_directory:

    Raises:
        InvalidAssetDataDirectoryError: if asset_data_directory is None.
    """
    if root_data_directory is None:
        raise InvalidDirectoryError('Expected an asset data '
                                             'directory, got: '
                                             f'{root_data_directory}.')

    root_data_directory = Path(root_data_directory)
    check_type(root_data_directory, Path, 'directory_path')
    if not root_data_directory.is_dir():
        raise ValueError(f'Expected an existing directory path, got: '
                         f'{root_data_directory}')
    return root_data_directory


def get_task_file_path(asset_data_directory: str, task_name: str,
                       data_type: str, item_name: str) -> str:
    """
    Args:
        asset_data_directory (str): asset data directory path (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources')
        task_name: 'Rig'
        data_type: 'skin', 'asset_structure'
        item_name: 'body_msh'

    Returns:
        File path based on given task, sub_folder and item_name.
    """
    typed_data_directory = retrieve_kabaret_asset_task_data_directory(asset_data_directory,
                                                                      task_name, data_type)
    return get_item_skin_file_path_from_root(typed_data_directory, item_name)


def get_task_skin_file_path(asset_data_directory, task_name, item_name):
    """Get Skin File Path."""
    return get_task_file_path(asset_data_directory, task_name, DataType.SKIN,
                              item_name)


def get_task_model_file_path(asset_data_directory, task_name, item_name):
    """Get Skin File Path."""
    return get_task_file_path(asset_data_directory, task_name, DataType.MODEL,
                              item_name)


def get_item_skin_file_path_from_root(typed_data_directory, item,
                                      ext=SKIN_DATA_EXT):
    """
    Args:
        typed_data_directory (str): root path (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig/skin')
        item (str): file name (item_name)
        ext (str): file extension ('jpg', 'json', 'xml')

    Returns (str):
        Computed path such as: 'root_path/item.ext'
    """
    item_directory = os.path.join(typed_data_directory, item)
    return get_latest_file_path_from_directory(item_directory, ext)
