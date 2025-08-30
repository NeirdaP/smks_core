from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.kabaret.burrow.exceptions import NoBurrowTaskError
from smks_core.src.pipe.kabaret.common import (find_closest_parent_of_type,
                                               find_attr_in_flow)
from smks_core.src.pipe.kabaret.exceptions import NoKabaretAssetError


def get_current_burrow_task() -> object:
    """
    Returns:
        Current Kabaret task instance based on _SESSION's parent objects.

    Raises:
        NoBurrowTaskError: If any exception is raised during
        find_closest_parent_of_type on a Kabaret session.
    """
    try:
        from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
            _SESSION)
        from smks_studio.flow.common.task import Task
        task = find_closest_parent_of_type(_SESSION.kabaret_context, Task)
        return task
    except Exception as e:
        LOGGER.warning(str(e))
        raise NoBurrowTaskError('Unable to identify any burrow task from the '
                                'scene.')

def get_task_name_from_burrow(task: object) -> str:
    """
    Return a string of given Kabaret task's name.
    """
    return task.name()


def get_maya_task_path(task: object, product=True) -> str:
    """
    Return either the default product path or the work path from given task
    Args:
        task: Burrow Task
        product: Set to True to return default Product path, Work otherwise

    Returns:
        file path
    """
    if product:
        return task.default_product().file_path()
    else:
        return task.get_default_work().file_path()


def get_path_basename_from_task(task):
    return task.path_basename()


def get_asset_from_task(task):
    """
    Return current asset from Maya Kabaret current_task.
    """
    task = get_current_burrow_task() if not task else task
    asset = find_attr_in_flow(task, 'asset')
    if asset is None:
        raise NoKabaretAssetError('Unable to identify any BurrowAsset from '
                                 f'task: {task}')
    return asset
