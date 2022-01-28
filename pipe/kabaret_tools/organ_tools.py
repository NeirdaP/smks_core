from smks_core.logging import LOGGER


def get_path_basename_from_task(task):
    LOGGER.info('Getting path basename from task (Organ)...')
    return task.scene.path_basename()


def get_maya_task_name(task):
    LOGGER.info('Getting maya task name from task (Organ)...')
    return task.name()


def get_facial_path_from_asset(asset):
    LOGGER.info('Getting facial path from asset (Organ)...')
    return asset.fx_setup.facial.get_direct_read_path()
