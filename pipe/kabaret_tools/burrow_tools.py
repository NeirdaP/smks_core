from smks_core.logging import LOGGER


FLOW = 'Burrow'
SUFFIX = '({})...'.format(FLOW)
ERROR_MESSAGE = 'Not implemented for {}'.format(FLOW)


def get_current_task():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup \
        import _SESSION
    LOGGER.info('Getting current_task{}'.format(SUFFIX))
    return _SESSION.kabaret_context._mng.parent.get_task()


def get_path_basename_from_task(task):
    LOGGER.info('Getting path basename from task{}'.format(SUFFIX))
    return task.path_basename()


def get_maya_task_name(task):
    LOGGER.info('Getting maya task name from task{}'.format(SUFFIX))
    return task.name()


def get_maya_task_path(task, product=True):
    """
    Return either the defaut product path or the work path from given task
    :param task: Burrow Task
    :param product: Set to True to return default Product path, Work otherwise
    :return: file path
    :rtype: path
    """
    LOGGER.info('Getting maya task path from task{}'.format(SUFFIX))
    if product:
        return task.default_product().file_path()
    else:
        return task.get_default_work().file_path()
    # return task.scene.path()


def get_facial_path_from_asset(asset):
    LOGGER.info('Getting facial path from asset{}'.format(SUFFIX))

    from smks_studio.flow.burrow.project.asset.setup import FacialTask

    task = asset.get_task_of_type(FacialTask)
    if task:
        return task.get_default_work().get_direct_read_path()
    raise RuntimeError("No Facial Task !")


def get_asset_type_name(asset):
    LOGGER.info('Getting asset_type_name from asset{}'.format(SUFFIX))
    return asset.ASSET_TYPE


def get_project_from_asset(asset):
    LOGGER.info('Getting project from asset{}'.format(SUFFIX))
    raise NotImplementedError(ERROR_MESSAGE)


def get_project_name_from_asset(asset):
    LOGGER.info('Getting project name from asset{}'.format(SUFFIX))
    raise NotImplementedError(ERROR_MESSAGE)
