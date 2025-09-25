# Standard Libraries
import os
from pathlib import Path
from typing import Union, Optional

# Core - Logging
from smks_core.src.logging.singletons import LOGGER

# Core - Files
from smks_core.src.files.json_tools import write_json_file
from smks_core.src.files.versionning import (
    get_incremented_file_path, get_latest_file_path_from_directory)

# Core - Maya
from smks_core.src.maya.nodes.naming.utils import (
    get_short_name, remove_namespaces_from_maya_name)

# Core - Pipe - Ayon
from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError
from smks_core.src.pipe.ayon.api import (get_ayon_asset,
                                         retrieve_ayon_asset_name,
                                         retrieve_ayon_project_name,
                                         get_ayon_task_name,
                                         get_ayon_root_data_directory,
                                         get_ayon_asset_task_skinning_data_directory,
                                         get_ayon_asset_task_data_directory,
                                         retrieve_ayon_project_anim_bank_directory)
from smks_core.src.pipe.ayon.common import AyonAsset
from smks_core.src.pipe.data_types import ASSET_STRUCTURE_DATA_TYPE
from smks_core.src.pipe.enums import (TaskType, DataType, DataTypesExtension)

# Core - Pipe - Exceptions
from smks_core.src.pipe.exceptions import (NoPipeAssetError,
                                           NoPipeAssetNameError,
                                           NoPipeProjectNameError,
                                           NoPipeTaskError,
                                           NoPipeRootDataDirectoryError,
                                           NoPipeAssetTaskDataDirectoryError,
                                           NoPipeAssetTaskSkinningDataDirectoryError,
                                           NoInitializedPipeDirectory,
                                           NoPipeAnimDataDirectoryError)

# Core - Pipe - Kabaret
from smks_core.src.pipe.kabaret.api import (retrieve_kabaret_asset,
                                            retrieve_kabaret_asset_name,
                                            retrieve_kabaret_project_name,
                                            get_kabaret_task_name,
                                            get_kabaret_root_data_directory,
                                            retrieve_kabaret_asset_task_data_directory,
                                            get_kabaret_asset_sources_directory,
                                            retrieve_kabaret_project_anim_bank_directory)
from smks_core.src.pipe.kabaret.common import KabaretAsset
from smks_core.src.pipe.kabaret.exceptions import (NoKabaretAssetError,
                                                   NoKabaretTaskError)

# Core - Python
from smks_core.src.files.utils import (init_directory, get_user_temp_directory,
                                       prepare_directory)
from smks_core.src.python.object_types import check_type


def retrieve_project_name_from_pipe() -> str:
    """

    Returns:

    Raises:
        NoPipeProjectNameError: if no project name could be identified either
        from Ayon or Kabaret (Burrow)
    """
    try:
        return retrieve_kabaret_project_name()
    except Exception as e:
        LOGGER.debug(str(e))
        LOGGER.debug('Unable to get project name from: '
                       'smks_core.pipe.kabaret.burrow package.')

    try:
        return retrieve_ayon_project_name()
    except Exception as e:
        LOGGER.debug(str(e))
        LOGGER.debug('Unable to get project name from: '
                     'smks_core.pipe.ayon.utils.get_ayon_project_name')

    raise NoPipeProjectNameError('Unable to retrieve any project name from '
                                 'the pipe.')


def resolve_anim_data_directory_from_pipe():
    try:
        return retrieve_ayon_project_anim_bank_directory()
    except Exception as e:
        LOGGER.warning(str(e))

    try:
        return retrieve_kabaret_project_anim_bank_directory()
    except Exception as e:
        LOGGER.warning(str(e))

    raise NoPipeAnimDataDirectoryError('Unable to resolve any '
                                       'anim_data_directory from pipe.')


def retrieve_asset_from_pipe() -> Union[KabaretAsset, AyonAsset]:
    """
    Returns: Ayon asset instance, Kabaret asset instance, or None.

    Raises:
        UnidentifiedAssetError: if no asset can be identified either from
        Ayon or Kabaret.
    """
    try:
        return get_ayon_asset()
    except NoAyonAssetError as e:
        LOGGER.warning(str(e))
        LOGGER.info('No Ayon asset could be found.')

    try:
        return retrieve_kabaret_asset()
    except NoKabaretAssetError as e:
        LOGGER.warning(str(e))
        LOGGER.info('No Kabaret asset could be found.')

    raise NoPipeAssetError('Unable to retrieve any asset from pipe.')


def retrieve_asset_name_from_pipe() -> str:
    """
    Returns:
        Asset name string.

    Raises:
        NoPipeAssetNameError: if not Pipe Asset could be identified.
    """
    LOGGER.debug('Trying to get AyonAsset name...')
    try:
        asset_name = retrieve_ayon_asset_name()
        if asset_name is None:
            LOGGER.debug('No Ayon asset could be found.')
        else:
            return asset_name
    except Exception as e:
        LOGGER.debug(str(e))

    LOGGER.debug('Trying to get Kabaret Asset name...')
    try:
        asset_name = retrieve_kabaret_asset_name()
        if asset_name is None:
            LOGGER.debug('No Kabaret asset could be found.')
        else:
            return asset_name
    except Exception as e:
        LOGGER.debug(str(e))

    raise NoPipeAssetNameError('Unable to retrieve any asset_name from pipe.')


def retrieve_bake_set_name_from_pipe() -> Optional[str]:
    """
    TODO - Update with Ayon assets when available
    Returns:

    """
    try:
        pipe_asset = retrieve_asset_from_pipe()
        return pipe_asset.get_bake_output_name()
    except Exception as e:
        LOGGER.warning(f'Unable to retrieve bake_set_name from pipe. {e}')

    return None


def identify_task_type_from_name(task_name: str) -> TaskType:
    try:
        return TaskType(task_name)
    except ValueError:
        _aliases = {'rigging': TaskType.RIG,
                    'rig': TaskType.RIG}
        return _aliases.get(task_name.lower())


def retrieve_task_type_from_pipe() -> TaskType:
    """
    Returns:
        TaskType instance

    Raises:
        NoPipeTaskError: if no PipeTask could be identified from either
        Ayon ot Kabaret (Burrow).
    """
    return identify_task_type_from_name(_retrieve_task_name_from_pipe())


# region Directory Functions
def retrieve_root_data_directory_from_pipe() -> Path:
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    LOGGER.debug(f'Retrieving asset_data_directory from the pipe...')
    try:
        return get_kabaret_root_data_directory()
    except NoKabaretTaskError as e:
        LOGGER.warning('Could not retrieve any asset_data_directory from '
                       f'Kabaret: {e}')

    try:
        return get_ayon_root_data_directory()
    except Exception as e:
        LOGGER.warning('Could not retrieve any asset_data_directory from '
                       f'Ayon: {e}')

    raise NoPipeRootDataDirectoryError('Unable to retrieve any '
                                        'asset_data_directory from the pipe.')


def retrieve_asset_data_directory_from_pipe() -> Path:
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    LOGGER.debug(f'Retrieving asset_data_directory from the pipe...')
    try:
        return get_kabaret_root_data_directory()
    except NoKabaretTaskError as e:
        LOGGER.warning('Could not retrieve any asset_data_directory from '
                       f'Kabaret: {e}')

    try:
        return get_ayon_root_data_directory()
    except Exception as e:
        LOGGER.warning('Could not retrieve any asset_data_directory from '
                       f'Ayon: {e}')

    raise NoPipeRootDataDirectoryError('Unable to retrieve any '
                                        'asset_data_directory from the pipe.')


def retrieve_task_data_directory(asset_data_directory: Path,
                                 task_type: TaskType):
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


def retrieve_asset_structure_directory(asset_data_directory, task_name):
    """
    Args:
        asset_data_directory:
        task_name:

    Returns str: <asset_data_directory>/Rig/asset_structure).
    """
    assert asset_data_directory, (f'Expected an asset_data_directory, '
                                  f'got: {asset_data_directory}')
    assert task_name, f'Expected a task_name, got: {task_name}.'
    asset_structure_directory = retrieve_kabaret_asset_task_data_directory(
        asset_data_directory, task_name, ASSET_STRUCTURE_DATA_TYPE.name)
    return asset_structure_directory


def retrieve_obj_export_temp_directory():
    """'C:\\Users\\SIMON~1.REY\\AppData\\Local\\Temp\\obj_export'"""
    user_temp_directory = get_user_temp_directory()
    return user_temp_directory.joinpath('obj_export')


def retrieve_script_data_directory(task_name: TaskType, data_type: DataType):
    """This function does not require any asset_data_directory."""
    asset_data_directory = retrieve_asset_data_directory_from_pipe()
    script_data_directory = retrieve_kabaret_asset_task_data_directory(
            asset_data_directory, task_name, data_type)
    return script_data_directory


def resolve_item_data_directory(item_data_root_directory: Path, item: str):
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


def get_initialized_pipe_directory(root_data_directory: Path,
                                   task_type: TaskType,
                                   data_type: DataType) -> Path:
    """
    Args:
        data_type:
        task_type:
        root_data_directory:

    Returns:
        A directory, based on given data_type_name, task_name and
        asset_data_directory. Initialized the directory if it does not already
        exist.
    """
    check_type(root_data_directory, Path, 'root_data_directory')
    check_type(task_type, TaskType, 'task_type')
    check_type(data_type, DataType, 'data_type')
    try:
        root_data_directory = get_kabaret_root_data_directory()
        return init_directory(retrieve_kabaret_asset_task_data_directory(
                root_data_directory, task_type, data_type))
    except Exception as e:
        LOGGER.warning('Unable to retrieve Kabaret asset task data '
                       f'directory: {e}')

    try:
        root_data_directory = get_ayon_root_data_directory()
        return init_directory(root_data_directory)
    except Exception as e:
        LOGGER.warning('Unable to retrieve Ayon asset task data '
                       f'directory: {e}')

    raise NoInitializedPipeDirectory('Unable to initialize a pipe directory '
                                     'either from Kabaret or Ayon.')

def get_asset_task_skinning_data_directory_from_pipe(
        task_type=TaskType.RIG) -> Path:
    """
    Root directory where all the task data can be exported or imported from:
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    try:
        print(f'Trying to get the best asset data directory from Kabaret...')
        asset_data_directory = get_kabaret_asset_sources_directory()
        return Path(asset_data_directory, task_type.value,
                    DataType.SKIN.value)
    except NoKabaretTaskError as e:
        print(str(e))

    try:
        print(f'Trying to get the best asset data directory from Ayon...')
        return get_ayon_asset_task_skinning_data_directory()
    except Exception as e:
        print(str(e))
    raise NoPipeAssetTaskSkinningDataDirectoryError('Expected an asset data '
                                                    'directory from pipe.')

def get_asset_task_pymonk_data_directory_from_pipe(task_type=TaskType.RIG) -> (
        Path):
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    print(f'Trying to get the best asset data directory from burrow...')
    try:
        asset_data_directory = get_kabaret_asset_sources_directory()
        return Path(asset_data_directory, task_type.value,
                    DataType.SKIN.value)
    except NoKabaretTaskError as e:
        print(str(e))

    try:
        return get_ayon_root_data_directory()
    except Exception as e:
        print(str(e))

    raise NoPipeAssetTaskDataDirectoryError('Expected an asset data directory '
                                        'from pipe, got None.')

def get_asset_task_item_skinning_data_directory_from_pipe(
        deformable_item: str) -> Path:
    skin_data_directory = get_asset_task_skinning_data_directory_from_pipe(
            TaskType.RIG)
    # skin_data_directory = get_skin_data_directory(task_name=TaskType.RIG,
    #                                               data_type=DataType.SKIN)
    return get_best_item_file_path(skin_data_directory, deformable_item,
            DataTypesExtension.SKIN, increment_state=False)


def save_remap_dict_to_json_file(item, remap_dict, increment_state=True,
                                 ext=DataTypesExtension.SKIN):
    # skin_data_directory = get_skin_data_directory(TaskType.RIG,
    #     DataType.SKIN)
    skin_data_directory = get_asset_task_skinning_data_directory_from_pipe(
            TaskType.RIG)
    LOGGER.info(f'skin_data_directory: {skin_data_directory}')

    file_path =  get_best_item_file_path(skin_data_directory, item, ext,
                                         increment_state)

    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(remap_dict, file_path)


def resolve_pipe_directory(asset_data_directory: Path,
                           data_type: DataType,
                           kabaret: bool=False) -> Path:
    """
    Resolve and initialize a directory Path, if it does not already exist,
    from an asset_data_directory and a data_type.
    Args:
        asset_data_directory:
        data_type:
        kabaret:

    Returns:
        An Existing directory Path instance
    """
    if kabaret:
        raise NotImplementedError('Please implement Kabaret logic (sources '
                                  'folder and task type).')
    return init_directory(Path(asset_data_directory, data_type.value))


def get_best_item_file_path(skin_data_directory: Path, item,
                            ext: str,
                            increment_state: bool=False,
                            file_suffix=None) -> Path:
    """

    Args:
        skin_data_directory:
        item:
        ext:
        increment_state: Set to True to return a non-existing incremented path
        file_suffix:

    Returns:

    """

    item_data_dir = resolve_item_data_directory(skin_data_directory, item)
    LOGGER.info(f'item_data_dir: {item_data_dir}')
    if increment_state:
        return get_incremented_file_path(item_data_dir, ext,
                                         file_suffix=file_suffix)
    return get_latest_file_path_from_directory(item_data_dir, ext)
# endregion


# region Public Function
def _retrieve_task_name_from_pipe() -> str:
    try:
        return get_ayon_task_name()
    except Exception as e:
        LOGGER.debug(str(e))
        LOGGER.debug('Unable to get task name from '
                     'smks_core.src.pipe.ayon.utils using '
                     'get_task_name_from_ayon() function.')

    try:
        return get_kabaret_task_name()
    except Exception as e:
        LOGGER.debug(str(e))
        LOGGER.debug('Unable to get task name from '
                       'smks_core.src.pipe.kabaret.burrow.tasts.get using '
                       'get_task_name_from_burrow() function.')

    raise NoPipeTaskError('Unable to get any task type  from the pipe.')
# endregion
