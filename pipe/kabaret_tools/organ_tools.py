FLOW = 'Organ'
SUFFIX = f'({FLOW})...'
ERROR_MESSAGE = f'Not implemented for {FLOW}'


def get_path_basename_from_task(task):
    return task.scene.path_basename()


def get_maya_task_name(task):
    return task.name()


def get_maya_task_path(task):
    return task.scene.path()


def get_facial_path_from_asset(asset):
    return asset.fx_setup.facial.get_direct_read_path()


def get_asset_type_name(asset):
    return asset.asset_type_name()


def get_project_from_asset(asset):
    return asset._mng.parent._mng.parent._mng.parent._mng.parent


def get_project_name_from_asset(asset):
    project = get_project_from_asset(asset)
    return project.name()
