from pathlib import Path

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.pipe.kabaret.burrow.exceptions import (
    NoBurrowAssetDataDirectoryError)
from smks_core.src.pipe.kabaret.burrow.assets import get_facial_path_from_asset
from smks_core.src.pipe.kabaret.burrow.tasks import identify_asset_from_task
from smks_core.src.pipe.kabaret.common import (KabaretTask, KabaretAsset,
                                               KabaretProject)

from smks_core.src.smks_utils.python import get_current_user

from smks_core.src.smks_utils.python.object_types import check_type


# @normpath
def get_project_path(project: KabaretProject) -> Path:
    path = Path(project.path())
    print(f'path: {path} type: {type(path)}')
    check_type(path, Path, 'path')
    return path


# @normpath
def get_asset_path(asset) -> Path:
    """
    Args:
        asset: Kabaret Asset instance

    Returns:
        given asset's root file path
    """
    return Path(asset.path())


# @normpath
def get_mod_path_from_asset(asset) -> Path:
    """
    Args:
        asset: Kabaret Asset instance

    Returns:
        given asset's mod file path
    """
    return Path(asset.mod.path())


# @normpath
def get_asset_sources_directory_from_asset(asset: KabaretAsset) -> Path:
    """
    Args:
        asset: Kabaret Asset instance

    Returns:
        given asset's sources path
    """
    return Path(asset.sources.path())


def get_users_directory_from_project(project: KabaretProject) -> Path:
    """
    Args:
        project: Kabaret Project instance

    Returns:
        Kabaret Project Users root directory (example:
        M:/KABARET_PROJECTS/JOBS/USERS)
    """
    project_path = get_project_path(project)
    return project_path.joinpath('USERS')


def get_user_directory_from_project(project, user=None) -> Path:
    """

    Args:
        project: Kabaret Project instance
        user:

    Returns:
        Specific project user's directory example:
        <project_path>/AWAY/Users/<user>'
        example: M:/KABARET_PROJECTS/JOBS/USERS/simonk
    """
    user = get_current_user() if user is None else user
    users_directory = get_users_directory_from_project(project)
    user_directory = users_directory.joinpath(user)
    # LOGGER.info(f'user_directory: {user_directory}')
    return user_directory


def identify_asset_sources_directory_from_task(task: KabaretTask) -> Path:
    """
    Args:
        task: Kabaret Task instance

    Returns:
        Example: M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    asset = identify_asset_from_task(task)
    asset_sources_directory = get_asset_sources_directory_from_asset(asset)
    # LOGGER.info(f'asset_sources_directory: {asset_sources_directory}')
    print(f'asset_sources_directory: {asset_sources_directory}')
    check_type(asset_sources_directory, Path)
    return asset_sources_directory


def get_burrow_root_data_directory(task: KabaretTask) -> Path:
    """
    Args:
        task (burrow.Task): Kabaret Task instance

    Returns:
        Kabaret task's directory, user's project directory

    Examples:
        M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    try:
        return identify_asset_sources_directory_from_task(task)
    except Exception as e:
        LOGGER.warning('Unable to resolve asset_data_directory from '
                       f'Burrow: {e}')
    raise NoBurrowAssetDataDirectoryError('Unable to resolve '
                                          'asset_data_directory from Burrow')


def get_burrow_asset_data_directory(task: KabaretTask) -> Path:
    raise NotImplementedError('Please rely on get_burrow_root_data_directory instead.')


def get_facial_file_path(task) -> Path:
    """
    Args:
        task:

    Returns:
        Facial file path from same asset as task
    """
    asset = identify_asset_from_task(task)
    return get_facial_path_from_asset(asset)
