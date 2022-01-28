from smks_core.logging import LOGGER


def get_path_basename_from_task(task):
    LOGGER.info('Getting path basename from task (Burrow)...')
    return task.path_basename()


def get_maya_task_name(task):
    LOGGER.info('Getting maya task name from task (Burrow)...')
    # return task._mng.object
    return task._task.name()


def get_facial_path_from_asset(asset):
    LOGGER.info('Getting facial path from asset (Burrow)...')

    from smks_studio.flow.burrow.project.asset.setup import FacialTask

    task = asset.get_task_of_type(FacialTask)
    if task:
        return task.get_default_work().get_direct_read_path()
    raise RuntimeError("No Facial Task !")
