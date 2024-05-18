import os

from smks_core.logging import LOGGER
from smks_core.pipe.kabaret.burrow.assets import get_facial_path_from_asset
from smks_core.pipe.kabaret.burrow.projects import get_burrow_project_from_task

from smks_core.pipe.kabaret.burrow.tasks.get import (get_asset_from_task,
                                                     get_current_burrow_task)
from smks_core.python.environments import get_current_user
from smks_core.python.file_paths import normpath


@normpath
def get_project_path(project) -> str:
    return project.path()


@normpath
def get_asset_path(asset):
    """
    :return: given asset's root file path
    :rtype: str
    """
    return asset.path()


@normpath
def get_mod_path_from_asset(asset):
    """
    :return: given asset's mod file path
    :rtype: str
    """
    return asset.mod.path()


@normpath
def get_asset_sources_directory_from_asset(asset):
    """

    Args:
        asset:

    Returns:
        given asset's sources path
    """
    return asset.sources.path()


def get_users_directory_from_project(project):
    """

    Args:
        project:

    Returns:
        Kabaret Project Users root directory (example:
        M:/KABARET_PROJECTS/JOBS/USERS)
    """

    users_directory = os.path.join(get_project_path(project), 'USERS')
    # LOGGER.info(f'users_directory: {users_directory}')
    return users_directory


def get_user_directory_from_project(project, user=None):
    """

    Args:
        project:
        user:

    Returns:
        Specific project user's directory example:
        <project_path>/AWAY/Users/<user>'
        example: M:/KABARET_PROJECTS/JOBS/USERS/simonk
    """
    user = get_current_user() if user is None else user
    users_directory = get_users_directory_from_project(project)
    user_directory = os.path.join(users_directory, user)
    # LOGGER.info(f'user_directory: {user_directory}')
    return user_directory


def get_asset_sources_directory_from_task(task):
    """

    Args:
        task:

    Returns:
        Example: M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
    """
    asset = get_asset_from_task(task)
    asset_sources_directory = get_asset_sources_directory_from_asset(asset)
    # LOGGER.info(f'asset_sources_directory: {asset_sources_directory}')
    return asset_sources_directory


def get_best_burrow_asset_data_directory(task: object) -> str:
    """
    Args:
        task (burrow.Task):

    Returns:
        Kabaret task's directory, user's project directory

    Examples:
        M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources
        M:/KABARET_PROJECTS/JOBS/USERS/simonk
    """
    # LOGGER.info(f'task: {task}')
    try:
        directory = get_asset_sources_directory_from_task(task)
        message = 'asset_sources_directory'
    except Exception as e:
        LOGGER.warning(str(e))
        LOGGER.info('Getting project_from_task')
        project = get_burrow_project_from_task(task)
        # LOGGER.info(f'project: {project}')

        directory = get_user_directory_from_project(project)
        message = 'project_user_directory'
    LOGGER.info(f'Returning {message}: {directory}')
    return directory


def get_facial_file_path(task):
    """
    Return facial file path from given task
    :return: string of facial file path
    :rtype: String
    """
    asset = get_asset_from_task(task)
    return get_facial_path_from_asset(asset)
