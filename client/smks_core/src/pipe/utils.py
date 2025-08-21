from typing import Optional

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.ui.dialogs import get_user_text_input, file_dialog
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.pipe.ayon.utils import get_ayon_project_name
from smks_core.src.pipe.config import DataTypesExtension, TaskType
from smks_core.src.pipe.kabaret.burrow.projects import (
    get_burrow_project_from_task, get_burrow_project_name)
from smks_core.src.pipe.kabaret.burrow.tasks.get import (
    get_current_burrow_task, get_asset_from_task, get_burrow_task_name)
from smks_core.src.pipe.kabaret.common import KabaretAsset
from smks_core.src.qt.dialogs.task_type_selection_dialog import (
    TaskTypeSelectionDialog)


# region Public Functions
def get_kabaret_asset() -> KabaretAsset:
    LOGGER.info('Getting Kabaret asset...')
    burrow_task = get_current_burrow_task()
    LOGGER.info(f'burrow_task: {burrow_task}')
    asset = get_asset_from_task(burrow_task)
    LOGGER.info(f'asset: {asset}')
    return asset


def get_project_name():
    try:
        current_task = get_current_burrow_task()
        project = get_burrow_project_from_task(current_task)
        return get_burrow_project_name(project)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get project name from: '
                       'smks_core.pipe.kabaret.burrow package.')

    try:
        return get_ayon_project_name()
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get project name from: '
                       'smks_core.pipe.ayon.utils.get_ayon_project_name')

    LOGGER.info('Getting project name from user input...')
    user_defined_project_name = get_user_text_input('project name')
    LOGGER.info(f'user_defined_project_name: {user_defined_project_name}')
    return user_defined_project_name


def get_kabaret_asset_name() -> Optional[str]:
    asset = get_kabaret_asset()
    LOGGER.info(f'asset: {asset}')
    if asset is None:
        return None
    asset_name = asset.name()
    LOGGER.info(f'asset_name: {asset_name}')
    return asset_name


def get_task_type() -> TaskType:
    try:
        current_task = get_current_burrow_task()
        task_name = get_burrow_task_name(current_task)
        return TaskType(task_name)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get task name from '
                       'smks_core.pipe.kabaret.burrow package.')
    return _get_task_type_from_user()


def get_existing_skin_file_path_from_user(starting_directory):
    """Ask User to select an existing skin file path"""
    user_choice = file_dialog(FileMode.SINGLE_EXISTING_FILE,
                              file_filter=f'*{DataTypesExtension.SKIN}',
                              starting_directory=starting_directory)
    LOGGER.info(f'user_choice: {user_choice}')
    if not user_choice:
        return
    user_file_path = user_choice
    LOGGER.info(f'Returning user_file_path to: {user_file_path}')
    return user_file_path
# endregion


# region Private Functions
def _get_task_type_from_user():
    LOGGER.info('Getting task type from user...')
    dialog = TaskTypeSelectionDialog()
    choice_index = dialog.exec_()
    LOGGER.info(f'choice_index: {choice_index}')
    user_defined_task_type = list(TaskType)[choice_index]
    LOGGER.info(f'user_defined_task_type: {user_defined_task_type}')
    return user_defined_task_type
# endregion
