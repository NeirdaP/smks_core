# Standard Libraries
from pathlib import Path

# Core - Logging
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.enums import TaskType, DataType

# Core - Python
from smks_core.src.python.object_types import check_type

# Core - Pipe - Kabaret
from smks_core.src.pipe.kabaret.burrow.directories import (
    get_best_burrow_asset_data_directory,
    get_asset_sources_directory_from_task)
from smks_core.src.pipe.kabaret.burrow.exceptions import NoBurrowTaskError
from smks_core.src.pipe.kabaret.burrow.projects import (
    get_burrow_project_from_task, get_burrow_project_name)
from smks_core.src.pipe.kabaret.burrow.tasks.get import (
    get_current_burrow_task, get_asset_from_task, get_task_name_from_burrow)
from smks_core.src.pipe.kabaret.common import KabaretAsset, KabaretProject
from smks_core.src.pipe.kabaret.constants import (ANIMBANK_DIRECTORY,
                                                  LIBRARIES_DIRECTORY,
                                                  COMMON_RESOURCES)
from smks_core.src.pipe.kabaret.exceptions import (NoKabaretTaskError,
                                                   NoKabaretAssetError)


def get_kabaret_task():
    try:
        return get_current_burrow_task()
    except NoBurrowTaskError as e:
        raise NoKabaretTaskError(str(e))


def get_kabaret_project() -> KabaretProject:
    kabaret_task = get_kabaret_task()
    return get_burrow_project_from_task(kabaret_task)


def get_kabaret_project_name() -> str:
    project = get_kabaret_project()
    return get_burrow_project_name(project)


def get_kabaret_asset() -> KabaretAsset:
    """
    Returns:
        KabaretAsset
    Raises:
        NoKabaretAssetError: if no asset could be identified
    """
    try:
        LOGGER.info('Trying to get Kabaret asset...')
        kabaret_task = get_kabaret_task()
        LOGGER.info(f'kabaret_task: {kabaret_task}')
        asset = get_asset_from_task(kabaret_task)
        LOGGER.info(f'asset: {asset}')
        if asset:
            return asset
    except NoBurrowTaskError as e:
        LOGGER.warning(str(e))
    raise NoKabaretAssetError('Unable to get any Kabaret Asset from pipe.')


def get_kabaret_asset_name() -> str:
    asset = get_kabaret_asset()
    LOGGER.info(f'asset: {asset}')
    asset_name = asset.name()
    LOGGER.info(f'asset_name: {asset_name}')
    return asset_name


def get_kabaret_task_name() -> str:
    kabaret_task = get_kabaret_task()
    return get_task_name_from_burrow(kabaret_task)


def get_kabaret_asset_sources_directory():
    kabaret_task = get_kabaret_task()
    return get_asset_sources_directory_from_task(kabaret_task)


def get_best_kabaret_asset_data_directory():
    print('Getting asset data directory from Kabaret...')
    kabaret_task = get_kabaret_task()
    return get_best_burrow_asset_data_directory(kabaret_task)


def get_kabaret_project_anim_bank_directory():
    kabaret_task = get_kabaret_task()
    asset = get_asset_from_task(kabaret_task)
    return Path(asset.path(),
                COMMON_RESOURCES, LIBRARIES_DIRECTORY, ANIMBANK_DIRECTORY)


def get_best_kabaret_asset_task_data_directory(asset_data_directory: Path,
                                               task_type: TaskType,
                                               data_type: DataType):
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig
    """
    task_data_directory = get_kabaret_asset_task_data_directory(
            asset_data_directory, task_type, data_type)
    return task_data_directory.joinpath(data_type.value)


def get_best_kabaret_asset_task_skin_data_directory(asset_data_directory: Path,
                                                    task_type: TaskType,
                                                    data_type: DataType):
    """
    Root directory where all the task data can be exported or imported from
    M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig/Skin
    """
    asset_task_data_directory = get_kabaret_asset_task_data_directory(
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


def get_kabaret_asset_task_data_directory(asset_data_directory: Path,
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
