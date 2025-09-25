# Standard Libraries
from pathlib import Path

# Core - Logging
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.enums import TaskType, DataType

# Core - Python
from smks_core.src.python.object_types import check_type

# Core - Pipe - Kabaret
from smks_core.src.pipe.kabaret.burrow.directories import (
    get_burrow_asset_data_directory,
    identify_asset_sources_directory_from_task, get_burrow_root_data_directory)
from smks_core.src.pipe.kabaret.burrow.exceptions import NoBurrowTaskError
from smks_core.src.pipe.kabaret.burrow.projects import (
    identify_kabaret_project_from_task, get_burrow_project_name)
from smks_core.src.pipe.kabaret.burrow.tasks import (
    retrieve_current_burrow_task, get_burrow_task_name,
    identify_asset_from_task)
from smks_core.src.pipe.kabaret.common import (KabaretAsset, KabaretProject,
                                               KabaretTask)
from smks_core.src.pipe.kabaret.constants import (ANIMBANK_DIRECTORY,
                                                  LIBRARIES_DIRECTORY,
                                                  COMMON_RESOURCES)
from smks_core.src.pipe.kabaret.exceptions import (NoKabaretTaskError,
                                                   NoKabaretAssetError)


def retrieve_kabaret_task() -> KabaretTask:
    try:
        return retrieve_current_burrow_task()
    except NoBurrowTaskError as e:
        raise NoKabaretTaskError(str(e))


def retrieve_kabaret_project() -> KabaretProject:
    kabaret_task = retrieve_kabaret_task()
    return identify_kabaret_project_from_task(kabaret_task)


def retrieve_kabaret_project_name() -> str:
    project = retrieve_kabaret_project()
    return get_burrow_project_name(project)


def retrieve_kabaret_asset() -> KabaretAsset:
    """
    Returns:
        KabaretAsset
    Raises:
        NoKabaretAssetError: if no asset could be identified
    """
    try:
        LOGGER.debug('Trying to get Kabaret asset...')
        kabaret_task = retrieve_kabaret_task()
        LOGGER.debug(f'kabaret_task: {kabaret_task}')
        asset = identify_asset_from_task(kabaret_task)
        LOGGER.debug(f'asset: {asset}')
        if asset:
            return asset
    except NoBurrowTaskError as e:
        LOGGER.warning(str(e))
    raise NoKabaretAssetError('Unable to get any Kabaret Asset from pipe.')


def retrieve_kabaret_asset_name() -> str:
    asset = retrieve_kabaret_asset()
    LOGGER.info(f'asset: {asset}')
    asset_name = asset.name()
    LOGGER.info(f'asset_name: {asset_name}')
    return asset_name


def get_kabaret_task_name() -> str:
    kabaret_task = retrieve_kabaret_task()
    return get_burrow_task_name(kabaret_task)


def get_kabaret_asset_sources_directory():
    kabaret_task = retrieve_kabaret_task()
    return identify_asset_sources_directory_from_task(kabaret_task)


def get_kabaret_root_data_directory():
    LOGGER.debug('Getting asset data directory from Kabaret...')
    kabaret_task = retrieve_kabaret_task()
    return get_burrow_root_data_directory(kabaret_task)


def get_kabaret_pymonk_asset_structure_directory(task_type: TaskType):
    LOGGER.debug('Getting pymonk asset structure directory from Kabaret...')
    kabaret_task = retrieve_kabaret_task()
    directory = get_burrow_asset_data_directory(kabaret_task)
    return Path(directory, task_type.value,
                DataType.ASSET_STRUCTURE.value)


def get_kabaret_pymonk_asset_guides_matrix_directory(task_type: TaskType):
    LOGGER.debug('Getting pymonk asset structure directory from Kabaret...')
    kabaret_task = retrieve_kabaret_task()
    directory = identify_asset_sources_directory_from_task(kabaret_task)
    return Path(directory, task_type.value,
                DataType.GUIDES.value)


def get_kabaret_pymonk_asset_guide_joints_shape_directory(task_type: TaskType):
    LOGGER.debug('Getting pymonk asset structure directory from Kabaret...')
    kabaret_task = retrieve_kabaret_task()
    directory = identify_asset_sources_directory_from_task(kabaret_task)
    return Path(directory, task_type.value, DataType.GUIDE_JOINTS_SHAPE.value)


def get_kabaret_pymonk_asset_anim_shape_directory(task_type: TaskType):
    LOGGER.debug('Getting pymonk asset structure directory from Kabaret...')
    kabaret_task = retrieve_kabaret_task()
    directory = identify_asset_sources_directory_from_task(kabaret_task)
    return Path(directory, task_type.value, DataType.ANIMS_SHAPE.value)


def retrieve_kabaret_project_anim_bank_directory():
    kabaret_task = retrieve_kabaret_task()
    asset = identify_asset_from_task(kabaret_task)
    return Path(asset.path(),
                COMMON_RESOURCES, LIBRARIES_DIRECTORY, ANIMBANK_DIRECTORY)


def get_best_kabaret_asset_task_data_directory(asset_data_directory: Path,
                                               task_type: TaskType,
                                               data_type: DataType):
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig
    """
    task_data_directory = retrieve_kabaret_asset_task_data_directory(
            asset_data_directory, task_type, data_type)
    return task_data_directory.joinpath(data_type.value)


def get_best_kabaret_asset_task_skin_data_directory(asset_data_directory: Path,
                                                    task_type: TaskType,
                                                    data_type: DataType):
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig/Skin
    """
    asset_task_data_directory = retrieve_kabaret_asset_task_data_directory(
            asset_data_directory, task_type)
    return asset_task_data_directory.joinpath(data_type.value)


def get_kabaret_task_data_directory(asset_data_directory: Path,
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


def retrieve_kabaret_asset_task_data_directory(asset_data_directory: Path,
                                               task_type: TaskType,
                                               data_type: DataType):
    """
    DEPRECATED - use: get_best_kabaret_asset_task_skin_data_directory()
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

    task_data_directory = get_kabaret_task_data_directory(asset_data_directory,
                                                          task_type)
    return task_data_directory.joinpath(data_type.value)
