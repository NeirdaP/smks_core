from typing import Optional

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maya_user_utils import get_user_text_input
from smks_core.src.pipe.ayon.utils import (get_ayon_project_name,
                                           get_task_name_from_ayon)
from smks_core.src.pipe.enums import TaskType
from smks_core.src.pipe.exceptions import (NoPipeTaskError,
                                           NoPipeProjectNameError)
from smks_core.src.pipe.kabaret.burrow.projects import (
    get_burrow_project_from_task, get_burrow_project_name)
from smks_core.src.pipe.kabaret.burrow.tasks.get import (
    get_current_burrow_task, get_asset_from_task, get_task_name_from_burrow)
from smks_core.src.pipe.kabaret.common import KabaretAsset


# region Public Functions
def get_kabaret_asset() -> KabaretAsset:
    LOGGER.info('Getting Kabaret asset...')
    burrow_task = get_current_burrow_task()
    LOGGER.info(f'burrow_task: {burrow_task}')
    asset = get_asset_from_task(burrow_task)
    LOGGER.info(f'asset: {asset}')
    return asset


def get_project_name() -> str:
    """

    Returns:

    Raises:
        NoPipeProjectNameError: if no project name could be identified either
        from Ayon or Kabaret (Burrow)
    """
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

    raise NoPipeProjectNameError('Unable to retrive any project name either '
                                 'from Ayon or Kabaret (Burrow).')


def get_kabaret_asset_name() -> Optional[str]:
    asset = get_kabaret_asset()
    LOGGER.info(f'asset: {asset}')
    if asset is None:
        return None
    asset_name = asset.name()
    LOGGER.info(f'asset_name: {asset_name}')
    return asset_name


def get_task_type_from_pipe() -> TaskType:
    """

    Returns:

    Raises:
        NoPipeTaskError: if no PipeTask could be identified from either
        Ayon ot Kabaret (Burrow).

    """
    try:
        task_name = get_task_name_from_ayon()
        return TaskType(task_name)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get task name from '
                       'smks_core.src.pipe.ayon.utils using '
                       'get_task_name_from_ayon() function.')

    try:
        current_task = get_current_burrow_task()
        task_name = get_task_name_from_burrow(current_task)
        return TaskType(task_name)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get task name from '
                       'smks_core.src.pipe.kabaret.burrow.tasts.get using '
                       'get_task_name_from_burrow() function.')

    raise NoPipeTaskError('Unable to get a task type either from Ayon or '
                          'Kabaret (Burrow).')
# endregion
