import os
from pathlib import Path

# Core
from smks_core.src.exceptions import DirectoryPathError
from smks_core.src.pipe.ayon.utils import get_task_file_path

# Core - Pipe
from smks_core.src.pipe.config import TaskType, DataType
from smks_core.src.pipe.data_types import ASSET_STRUCTURE_DATA_TYPE
from smks_core.src.pipe.exceptions import (DirectoryError,
                                           NoPipeAssetDataDirectoryError)
from smks_core.src.pipe.kabaret.burrow.exceptions import NoBurrowTaskError
from smks_core.src.pipe.kabaret.burrow.directories import (
    get_best_burrow_asset_data_directory)

# Core - Maya
from smks_core.src.maya.nodes.naming.utils import (
    get_short_name, remove_namespaces_from_maya_name)
from smks_core.src.maya.files.file_paths import get_scene_full_path
from smks_core.src.maya.ui.dialogs import file_dialog
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.pipe.kabaret.burrow.tasks.get import get_current_burrow_task

# Core - Python
from smks_core.src.python.file_paths.creaters import prepare_directory
from smks_core.src.python.file_paths.getters import get_user_temp_directory
from smks_core.src.python.object_types import check_type


def get_obj_export_temp_directory():
    """'C:\\Users\\SIMON~1.REY\\AppData\\Local\\Temp\\obj_export'"""
    user_temp_directory = get_user_temp_directory()
    return user_temp_directory.joinpath('obj_export')


def get_smks_core_logs_directory(logger_name='smks_core'):
    """'C:\\Users\\SIMON~1.REY\\AppData\\Local\\Temp\\smks_core_logs'"""
    user_temp_directory = get_user_temp_directory()
    directory_path = user_temp_directory.joinpath(f'{logger_name}_logs')
    prepare_directory(directory_path)
    return directory_path.joinpath(f'{logger_name}_log.txt')


def get_custom_asset_data_directory():
    directory_path_str = file_dialog(file_mode=FileMode.DIR_NAME,
                                     starting_directory=get_scene_full_path())
    if directory_path_str is None:
        raise DirectoryError(f'Expected a directory from User, got: '
                             f'{directory_path_str}.')
    directory_path = Path(directory_path_str)
    check_type(directory_path, Path, 'directory_path')
    if not directory_path.is_dir():
        raise ValueError(f'Expected an existing directory path, got: '
                         f'{directory_path}')
    return directory_path


def get_asset_data_directory_from_pipe() -> Path:
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    print(f'Trying to get the best asset data directory from burrow...')
    try:
        burrow_task = get_current_burrow_task()
        return get_best_burrow_asset_data_directory(burrow_task)
    except NoBurrowTaskError as e:
        print(str(e))

    try:
        return get_task_file_path()
    except Exception as e:
        print(str(e))

    raise NoPipeAssetDataDirectoryError('Expected an asset data directory from '
                                    'pipe, got None.')


def get_task_data_directory(asset_data_directory: Path, task_type: TaskType):
    """
    <asset_data_directory>/Rig
    Args:
        asset_data_directory (str): asset data directory path (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources')
        task_type (str): task name (examples: 'Rig', 'Facial').

    Returns (str): asset skin data directory (<asset_data_directory>/Rig).
    """
    check_type(asset_data_directory, Path, 'asset_data_directory')
    check_type(task_type, TaskType, 'task_name')
    return asset_data_directory.joinpath(str(task_type.value))


def get_typed_data_directory(asset_data_directory: Path, task_type: TaskType,
                             data_type: DataType):
    """
    <asset_data_directory>/Rig/skin
    Args:
        asset_data_directory: (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources').
        task_type: (example: TaskType.RIG)
        data_type: (example: 'skin', 'asset_structure', 'shapes').

    Returns: example: <asset_data_directory>/Rig/skin.

    """
    if not asset_data_directory:
        raise ValueError(f'Expected an asset_data_directory, got: '
                         f'{asset_data_directory}')

    if not data_type:
        raise ValueError(f'Expected a data_type, got: {data_type}')

    check_type(asset_data_directory, Path)
    check_type(data_type, DataType)

    task_data_directory = get_task_data_directory(asset_data_directory,
                                                  task_type)
    return task_data_directory.joinpath(data_type.value)


def get_asset_structure_directory(asset_data_directory, task_name):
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
    return asset_structure_directory


def get_skin_data_directory(task_name: TaskType, data_type: DataType):
    """This function does not require any asset_data_directory."""
    asset_data_directory = get_asset_data_directory_from_pipe()
    skin_data_directory = get_typed_data_directory(asset_data_directory,
                                                   task_name, data_type)
    return skin_data_directory

def get_script_data_directory(task_name: TaskType, data_type: DataType):
    """This function does not require any asset_data_directory."""
    asset_data_directory = get_asset_data_directory_from_pipe()
    script_data_directory = get_typed_data_directory(asset_data_directory,
                                                     task_name, data_type)
    return script_data_directory


def get_item_data_directory(item_data_root_directory: Path, item: str):
    """

        item_data_root_directory: 'C:/folder'
        item: 'shirt'

    Returns: 'C:/folder/shirt'
    """
    # print(f'item_data_root_directory: {item_data_root_directory}')
    # item = get_pymel_item(item)
    # node_name = item.nodeName(stripNamespace=True)
    short_name = get_short_name(item)
    node_name = remove_namespaces_from_maya_name(short_name)
    return item_data_root_directory.joinpath(node_name)


def init_directory(directory_path) -> Path:
    if '.' in os.path.basename(directory_path):
        raise DirectoryPathError(f'Expected a directory with no ., got: '
                                 f'{directory_path}')
    if directory_path is None:
        raise RuntimeError('No path selected.')
    prepare_directory(directory_path)
    return Path(directory_path)


def get_initialized_directory(asset_data_directory: Path,
                              task_type: TaskType,
                              data_type: DataType):
    """
    Args:
        data_type:
        task_type:
        asset_data_directory:

    Returns:
        A directory, based on given data_type_name, task_name and
        asset_data_directory. Initialized the directory if it does not already
        exist.
    """
    check_type(asset_data_directory, Path, 'asset_data_directory')
    check_type(task_type, TaskType, 'task_type')
    check_type(data_type, DataType, 'data_type')
    typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                    task_type, data_type)
    return init_directory(typed_data_directory)
