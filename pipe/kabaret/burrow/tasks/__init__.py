from smks_core.pipe.kabaret.common import (find_closest_parent_of_type,
                                           find_attr_in_flow, )


def get_current_task() -> object:
    """
    Returns:
        Current Kabaret task instance based on _SESSION's parent objects.
    """
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    from smks_studio.flow.common.task import Task
    task = find_closest_parent_of_type(_SESSION.kabaret_context, Task)
    return task


def get_task_name(task) -> str:
    """
    Return a string of given Kabaret task's name.
    """
    return task.name()

def get_current_task_name():
    current_task = get_current_task()
    current_task_name = get_task_name(current_task)
    return current_task_name


def get_maya_task_path(task, product=True) -> str:
    """
    Return either the default product path or the work path from given task
    :param task: Burrow Task
    :param product: Set to True to return default Product path, Work otherwise
    :return: file path
    :rtype: path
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
    task = get_current_task() if not task else task
    asset = find_attr_in_flow(task, 'asset')
    return asset
