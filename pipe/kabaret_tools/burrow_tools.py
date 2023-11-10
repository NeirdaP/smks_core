from smks_core.logging import LOGGER


FLOW = 'Burrow'
SUFFIX = f'({FLOW})...'
ERROR_MESSAGE = f'Not implemented for {FLOW}'


def get_current_task():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    return _SESSION.kabaret_context._mng.parent.get_task()


def get_path_basename_from_task(task):
    return task.path_basename()


def get_maya_task_name(task):
    return task.name()


def get_maya_task_path(task, product=True):
    """
    Return either the defaut product path or the work path from given task
    :param task: Burrow Task
    :param product: Set to True to return default Product path, Work otherwise
    :return: file path
    :rtype: path
    """
    if product:
        return task.default_product().file_path()
    else:
        return task.get_default_work().file_path()
    # return task.scene.path()


def get_facial_path_from_asset(asset):
    from smks_studio.flow.burrow.project.asset.rig import FacialTask

    task = asset.get_task_of_type(FacialTask)
    if task:
        return task.get_default_work().get_direct_read_path()
    raise RuntimeError("No Facial Task !")


def get_asset_type_name(asset):
    return asset.ASSET_TYPE


def get_project_from_asset(asset):
    raise NotImplementedError(ERROR_MESSAGE)


def get_project_name_from_asset(asset):
    raise NotImplementedError(ERROR_MESSAGE)

def add_selected_to_gpu_controller_set():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    _SESSION.kabaret_context.add_to_gpu_controllers.run("OK")
