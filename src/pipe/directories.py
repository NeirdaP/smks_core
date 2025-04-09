import os
from pathlib import Path

from smks_core.src.exceptions import DirectoryPathError
from smks_core.src.logging import LOGGER
from smks_core.src.maya.files.file_paths import get_scene_full_path

from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.maya.ui.dialogs import file_dialog
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.pipe.config import TaskType
from smks_core.src.pipe.exceptions import DirectoryError


from smks_core.src.pymonk.core.data_types import (ASSET_STRUCTURE_DATA_TYPE)
from smks_core.src.python.file_paths import (get_user_directory,
                                             get_user_temp_directory,
                                             prepare_directory)
from smks_core.src.python.object_types import check_type


def get_obj_export_temp_directory():
    """'C:\\Users\\SIMON~1.REY\\AppData\\Local\\Temp\\obj_export'"""
    return os.path.join(get_user_temp_directory(), 'obj_export')


def get_custom_asset_data_directory():
    directory_path = file_dialog(file_mode=FileMode.DIR_NAME,
                       starting_directory=get_scene_full_path())
    check_type(directory_path, str, 'directory_path')
    if not os.path.isdir(directory_path):
        raise ValueError(f'Expected an existing directory path, got: '
                         f'{directory_path}')
    return directory_path


def get_asset_data_directory() -> str:
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    try:
        from smks_core.src.pipe.kabaret.burrow.directories import (
            get_best_burrow_asset_data_directory)
        from smks_core.src.pipe.kabaret.burrow.tasks.get import (
            get_current_burrow_task)
        LOGGER.info(f'Trying to get best asset data directory from burrow...')
        burrow_task = get_current_burrow_task()
        asset_data_directory = get_best_burrow_asset_data_directory(
                burrow_task)
    except Exception as e:
        LOGGER.error(f'{e}')
        try:
            LOGGER.info(f'Returning custom asset data directory...')
            asset_data_directory = get_custom_asset_data_directory()
        except Exception as e:
            LOGGER.error(f'{e}')
            LOGGER.info(f'Returning default user_path...')
            asset_data_directory = get_user_directory()

    if not asset_data_directory:
        raise DirectoryError('Unable to define any asset data directory.')
    return asset_data_directory


def get_task_data_directory(asset_data_directory: str, task_name: TaskType):
    """
    <asset_data_directory>/Rig
    Args:
        asset_data_directory (str): asset data directory path (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources')
        task_name (str): task name (examples: 'Rig', 'Facial').

    Returns (str): asset skin data directory (<asset_data_directory>/Rig).
    """
    assert asset_data_directory, (f'Expected an asset_data_directory, '
                                  f'got: {asset_data_directory}')
    assert task_name, f'Expected a task_name, got: {task_name}.'
    asset_skin_export_directory = os.path.join(asset_data_directory,
                                               str(task_name))
    # LOGGER.info(f'asset_skin_export_directory: {asset_skin_export_directory}')
    return asset_skin_export_directory


def get_typed_data_directory(asset_data_directory: str, task_name: TaskType,
                             data_type: str):
    """
    <asset_data_directory>/Rig/skin
    Args:
        asset_data_directory: (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources').
        task_name: (example: 'Rig')
        data_type: (example: 'skin', 'asset_structure', 'shapes').

    Returns: example: <asset_data_directory>/Rig/skin.

    """
    if not asset_data_directory:
        raise ValueError(f'Expected an asset_data_directory, got: '
                         f'{asset_data_directory}')
    if not task_name:
        raise ValueError(f'Expected a task_name, got: {task_name}')
    if not data_type:
        raise ValueError(f'Expected a data_type, got: {data_type}')

    check_type(asset_data_directory, str)
    check_type(task_name, TaskType)
    check_type(data_type, str)

    task_data_directory = get_task_data_directory(asset_data_directory,
                                                  task_name)
    typed_data_directory = os.path.join(task_data_directory, data_type)
    return typed_data_directory


def get_asset_structure_directory(asset_data_directory, task_name) -> str:
    """

    Args:
        asset_data_directory:
        task_name:

    Returns str: <asset_data_directory>/Rig/asset_structure).
    """
    assert asset_data_directory, (f'Expected an asset_data_directory, '
                                  f'got: {asset_data_directory}')
    assert task_name, f'Expected a task_name, got: {task_name}.'
    asset_structure_directory = get_typed_data_directory(
        asset_data_directory, task_name, ASSET_STRUCTURE_DATA_TYPE.name)
    # LOGGER.info(f'asset_structure_directory: {asset_structure_directory}')
    return asset_structure_directory


def get_skin_data_directory(task_name: str, data_type: str):
    """This function does not require any asset_data_directory."""
    asset_data_directory = get_asset_data_directory()
    skin_data_directory = get_typed_data_directory(asset_data_directory,
                                                   task_name, data_type)
    return skin_data_directory

def get_script_data_directory(task_name: str, data_type: str):
    """This function does not require any asset_data_directory."""
    asset_data_directory = get_asset_data_directory()
    script_data_directory = get_typed_data_directory(asset_data_directory,
                                                     task_name, data_type)
    return script_data_directory


def get_item_data_directory(item_data_root_directory, item):
    """

    Args:
        item_data_root_directory: 'C:/folder'
        item: 'shirt'

    Returns: 'C:/folder/shirt'
    """
    # LOGGER.info(f'item_data_root_directory: {item_data_root_directory}')
    item = get_pymel_item(item)
    node_name = item.nodeName(stripNamespace=True)
    return os.path.join(item_data_root_directory, node_name)


def init_directory(directory_path) -> Path:
    if '.' in os.path.basename(directory_path):
        raise DirectoryPathError(f'Expected a directory with no ., got: '
                                 f'{directory_path}')
    if directory_path is None:
        raise RuntimeError('No path selected.')
    prepare_directory(directory_path)
    return Path(directory_path)


def get_initialized_directory(asset_data_directory,
                              task_name: TaskType,
                              data_type_name: str):
    """
    Args:
        data_type_name:
        task_name:
        asset_data_directory:

    Returns:
        A directory, based on given data_type_name, task_name and
        asset_data_directory. Initialized the directory if it does not already
        exist.
    """
    check_type(data_type_name, str, 'data_type_name')
    typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                    task_name,
                                                    data_type_name)
    return init_directory(typed_data_directory)
