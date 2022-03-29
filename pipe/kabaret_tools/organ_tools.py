from smks_core.logging import LOGGER


FLOW = 'Organ'
SUFFIX = '({})...'.format(FLOW)
ERROR_MESSAGE = 'Not implemented for {}'.format(FLOW)


def get_path_basename_from_task(task):
    LOGGER.info('Getting path basename from task{}'.format(SUFFIX))
    return task.scene.path_basename()


def get_maya_task_name(task):
    LOGGER.info('Getting maya task name from task{}'.format(SUFFIX))
    return task.name()


def get_maya_task_path(task):
    LOGGER.info('Getting maya task path from task{}'.format(SUFFIX))
    return task.scene.path()


def get_facial_path_from_asset(asset):
    LOGGER.info('Getting facial path from asset{}'.format(SUFFIX))
    return asset.fx_setup.facial.get_direct_read_path()


def get_asset_type_name(asset):
    LOGGER.info('Getting asset_type_name from asset{}'.format(SUFFIX))
    return asset.asset_type_name()


def get_project_from_asset(asset):
    LOGGER.info('Getting project from asset{}'.format(SUFFIX))
    return asset._mng.parent._mng.parent._mng.parent._mng.parent


def get_project_name_from_asset(asset):
    LOGGER.info('Getting project name from asset{}'.format(SUFFIX))
    project = get_project_from_asset(asset)
    return project.name()
