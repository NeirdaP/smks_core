import os
from smks_core.logging import LOGGER
from smks_core.pipe import (kabaret_tools as kbt, GUIDES_DATA_FOLDER_NAME,
                            GUIDES_DATA_EXT, ASSET_STRUCTURE_DATA_EXT,
                            ASSET_STRUCTURE_DATA_FOLDER_NAME,
                            SHAPES_DATA_FOLDER_NAME, SHAPES_DATA_EXT, )
from smks_core.pipe import tools
from smks_core.pipe import versioning
from smks_core.pipe import SKIN_DATA_FOLDER_NAME, SKIN_DATA_EXT


MODEL_DATA_FOLDER_NAME = 'model'
MAYA_PATH_SEPARATOR = '/'


def split_path(file_path):
    """
    split_path.

    Return a list of split path parts whatever separator has been provided.
    """
    split_parts = []
    for separator in (MAYA_PATH_SEPARATOR, '\\'):
        path_parts = file_path.split(separator)
        if len(path_parts) > len(split_parts):
            split_parts = list(path_parts)
    return split_parts


def check_file(file_path):
    """Return True if given file_apth exists of False otherwise."""
    return os.path.isfile(file_path)


def check_file_exists(file_path):
    """Check if file exists."""
    return os.path.isfile(file_path)


def get_facial_file_path(task):
    """
    Return facial file path from given task
    :return: string of facial file path
    :rtype: String
    """
    asset = kbt.get_asset_from_task(task)
    return kbt.get_facial_path_from_asset(asset)


def get_item_skin_export_path_from_root(root_path, item, ext=SKIN_DATA_EXT):
    """
    :return: skin data export file path located in asset/sources
    :rtype: str
    """
    dirname = os.path.join(root_path, item)
    LOGGER.info('dirname: {}'.format(dirname))

    latest_version = versioning.get_latest_version(dirname, ext)
    LOGGER.info('latest_version: {}'.format(latest_version))
    if latest_version is None:
        latest_version = '{:0>3}'.format(1)

    basename = '.'.join([latest_version, ext])
    LOGGER.info('basename: {}'.format(basename))

    item_skin_export_path = os.path.join(dirname, basename)
    LOGGER.info('item_skin_export_path: {}'.format(item_skin_export_path))
    return item_skin_export_path


def get_asset_guides_export_path_from_root(root_path, ext=GUIDES_DATA_EXT):
    """
    :return: guides data export file path located in asset/sources
    :rtype: str
    """
    # dirname = os.path.join(root_path, asset_name)
    # LOGGER.info('dirname: {}'.format(dirname))

    latest_version = versioning.get_latest_version(root_path, ext)
    LOGGER.info('latest_version: {}'.format(latest_version))
    if latest_version is None:
        latest_version = '{:0>3}'.format(1)

    basename = '.'.join([latest_version, ext])
    LOGGER.info('basename: {}'.format(basename))

    item_skin_export_path = os.path.join(root_path)
    LOGGER.info('item_skin_export_path: {}'.format(item_skin_export_path))
    return item_skin_export_path


def get_asset_shapes_export_path_from_root(root_path, ext=SHAPES_DATA_EXT):
    """
    :return: shapes data export file path located in asset/sources
    :rtype: str
    """
    # dirname = os.path.join(root_path, asset_name)
    # LOGGER.info('dirname: {}'.format(dirname))

    latest_version = versioning.get_latest_version(root_path, ext)
    LOGGER.info('latest_version: {}'.format(latest_version))
    if latest_version is None:
        latest_version = '{:0>3}'.format(1)

    basename = '.'.join([latest_version, ext])
    LOGGER.info('basename: {}'.format(basename))

    item_shape_export_path = os.path.join(root_path)
    LOGGER.info('item_shape_export_path: {}'.format(item_shape_export_path))
    return item_shape_export_path


def get_task_root_path(task=None):
    LOGGER.info(task)
    task = kbt.get_current_task() if task is None else task
    LOGGER.info(task)
    try:
        return kbt.get_asset_sources_path_from_task(task)
    except AttributeError:
        return tools.get_project_user_path(kbt.get_project_from_task(task))


def get_task_path(task=None):
    """
    Return Kabaret task path or, if an exception is raised, the user directory.
    :param task: optional kabaret task
    :type task: Task
    :return: path
    :rtype: str
    """
    try:
        task = kbt.get_current_task() if task is None else task
        root_path = get_task_root_path(task)
        task_name = kbt.get_maya_task_name(task)
        LOGGER.info('task_name: {}'.format(task_name))
        return os.path.join(root_path, task_name)
    except Exception as e:
        LOGGER.warning(str(e))
        return os.path.expanduser("~")


def get_task_skin_file_path(item_name, task=None):
    """Get Skin File Path."""
    skin_root_path = os.path.join(get_task_path(task), SKIN_DATA_FOLDER_NAME)
    return get_item_skin_export_path_from_root(skin_root_path, item_name)


def get_task_model_file_path(item_name, task=None):
    """Get Skin File Path."""
    skin_root_path = os.path.join(get_task_path(task), MODEL_DATA_FOLDER_NAME)
    return get_item_skin_export_path_from_root(skin_root_path, item_name)


def get_task_guides_file_path(task=None):
    """Get Guides Matrix File Path."""
    guides_data_path = os.path.join(get_task_path(task),
                                    GUIDES_DATA_FOLDER_NAME)
    return get_asset_guides_export_path_from_root(guides_data_path,
                                                  ext=GUIDES_DATA_EXT)

def get_task_shapes_file_path(task=None):
    """

    Args:
        task:

    Returns:

    """
    shapes_data_path = os.path.join(get_task_path(task),
                                    SHAPES_DATA_FOLDER_NAME)
    return get_asset_shapes_export_path_from_root(shapes_data_path,
                                                  ext=GUIDES_DATA_EXT)


def get_task_asset_structure_file_path(task=None,
                                       folder=ASSET_STRUCTURE_DATA_FOLDER_NAME,
                                       ext=ASSET_STRUCTURE_DATA_EXT) -> str:
    """
    :param task: optional Kabaret task instance. If None, current task will
    be used by default.
    :param folder: asset structure data folder name (str).
    :param ext: asset structure data file extension (str).
    :return: default directory where Asset Structure data should be exported
    based on the current Kabaret asset instance.
    """
    default_directory = os.path.join(get_task_path(task), folder)
    return get_asset_guides_export_path_from_root(default_directory, ext=ext)

def get_shapes_file_path(scene_type):
    """Get shapes file path."""
    asset = get_scene_info('asset')
    return os.path.join(
        get_user_file_path(),
        asset,
        'shapes_data',
        '{}_shapes_data_export.json'.format(scene_type))


def get_maya_path(file_path):
    normalized_file_path = os.path.normpath(file_path)
    LOGGER.info('normalized_file_path: {}'.format(normalized_file_path))
    maya_file_path = normalized_file_path.replace('\\', MAYA_PATH_SEPARATOR)
    LOGGER.info('maya_file_path: {}'.format(maya_file_path))
    return maya_file_path


def get_default_file_path(
        scene_type, version='VALID', item=None, versionned=False):
    """Get Default File Path."""
    LOGGER.info('Getting default_file_path...')

    current_task = kbt.get_current_task()

    # get current scene path --------------------------------------------------
    # current_file_path = get_scene_info('file_path')
    root_path = None
    try:
        root_path = kbt.get_maya_task_path(current_task)
    except AttributeError:
        project = kbt.get_project_from_task(current_task)
        user = tools.get_current_user()
        # Use project_user_path ass root_path
        root_path = tools.get_project_user_path(project, user=user)

    LOGGER.info('root_path: {}'.format(root_path))
    # -------------------------------------------------------------------------

    # get current_scene_type --------------------------------------------------
    # current_scene_type = get_scene_info('scene_type')
    current_scene_type = kbt.get_maya_task_name(current_task)
    LOGGER.info('current_scene_type: {}'.format(current_scene_type))
    # -------------------------------------------------------------------------

    if item:
        try:
            node_name = item.nodeName(stripNamespace=True)
        except AttributeError:
            node_name = item.split(':')[-1].split('.')[0]

        if scene_type == 'skin':
            return get_task_skin_file_path(node_name, task=current_task)
        elif scene_type == 'model':
            return get_task_model_file_path(node_name, task=current_task)

    if current_scene_type == scene_type:
        return root_path

    elif scene_type == 'shapes':
        return get_shapes_file_path(current_scene_type)

    # get file_path -----------------------------------------------------------
    file_path = root_path.replace(current_scene_type, scene_type)
    if scene_type == 'facial':
        file_path = get_facial_file_path(current_task)
    LOGGER.info('file_path: {}'.format(file_path))
    # -------------------------------------------------------------------------

    # get current_file_name ---------------------------------------------------
    current_file_name = kbt.get_path_basename_from_task(current_task)
    LOGGER.info('current_file_name: {}'.format(current_file_name))
    # -------------------------------------------------------------------------
    file_name = current_file_name.replace(current_scene_type, scene_type)
    valid_prefix = '{}='.format(version) if version else ''
    if valid_prefix not in file_name:
        file_name = '{}{}'.format(valid_prefix, file_name)
    LOGGER.info('file_name: {}'.format(file_name))
    # -------------------------------------------------------------------------

    dir_path = get_maya_path(file_path)

    # Compute full_path -------------------------------------------------------
    if versionned:
        if item is None:
            raise RuntimeError('item is {}'.format(item))
        full_path = MAYA_PATH_SEPARATOR.join([dir_path, node_name, file_name])
    else:
        full_path = MAYA_PATH_SEPARATOR.join([dir_path, file_name])
    LOGGER.info('full_path: {}'.format(full_path))
    # -------------------------------------------------------------------------

    return get_maya_path(full_path)


# def get_timestamp():
#     """return current time as a timestamp yyyymmddhhmmss."""
#     timestamp = 'yyyymmddhhmmss'
#     return timestamp


def get_default_versionned_file_path(scene_type, version='VALID', item=None):
    LOGGER.info(
        'Returning default versionned file path for item \'{}\''.format(item))
    return get_default_file_path(scene_type, version, item, versionned=True)


def prepare_directory(dirname):
    """
    Create given directory, including missing parent directories only if it
    does not already exist
    """
    LOGGER.info('creating directories if necessary...')
    if not os.path.isdir(dirname):
        os.makedirs(dirname)


def get_project_from_scene():
    """Return project example: P:/KABARET_PROJECTS."""
    project = get_scene_info('project')
    return project


def get_current_project():
    """Return the currrent project from file name."""
    LOGGER.debug('Getting current project...')
    current_project = get_project_from_scene()
    if current_project:
        LOGGER.debug("current_project: '{}'".format(current_project))
    else:
        LOGGER.warning(
            "Unable to find current_project from file name. !!")
    return current_project


def get_asset_file_path(
        asset_name,
        drive='P:',
        project='current',
        asset_type='same',
        version='VALID'):
    """Return a file path from a given asset name."""
    if project == 'current':
        project = get_project_from_scene()

    if asset_type == 'same':
        asset_type = get_scene_info('asset_type')

    return os.path.join(
        drive,
        os.path.sep,
        'KABARET_PROJECTS',
        project,
        'WORK',
        'banks',
        'Bank',
        asset_type,
        asset_name,
        'shad_anim',
        '{}={}_for_anim.ma'.format(version, asset_name),
    )

# Scene Info
# def get_scene_info(queried_part, path=None):
#     """Query scene name infos (project or root_name)."""
#     LOGGER.debug('Queried part: {}'.format(queried_part))
#     queriable_parts = (
#         'root', 'project', 'asset_type', 'scene_type', 'file_path',
#         'file_name', 'asset', 'version')
#     LOGGER.debug('queriable_parts: {}'.format(queriable_parts))
#     if queried_part not in queriable_parts:
#         raise NameError(
#             "queried_part '{}' is not queriable.".format(queried_part))
#     # -------------------------------------------------------------------------

#     if not path:
#         # Get scene_full_path -------------------------------------------------
#         scene_full_path = scene.get_scene_full_path()
#         if not scene_full_path:
#             LOGGER.warning("Current scene is untitled.")
#             return ''
#         LOGGER.debug('scene_full_path: {}'.format(scene_full_path))
#         # ----------------------------------------------------------------------
#     else:
#         if not os.path.isfile(path):
#             RuntimeError("provided path \n'{}'\n does not exist!".format(path))
#         scene_full_path = path
#     LOGGER.debug('scene_full_path: {}'.format(scene_full_path))

#     scene_parts = split_path(scene_full_path)
#     LOGGER.debug('scene_parts: {}'.format(scene_parts))

#     file_path = '/'.join(scene_parts[:-1])
#     LOGGER.debug('file_path: {}'.format(file_path))

#     # Check Root Name ---------------------------------------------------------
#     expected_root_names = ['PROJECTS', 'KABARET_PROJECTS']
#     if not scene_parts:
#         return ''
#     LOGGER.debug('scene_parts[1]: {}'.format(scene_parts[1]))
#     if scene_parts[1] not in expected_root_names:
#         raise NameError(
#             "scene_parts[1] {} is not in expected_root_names {}"
#             .format(scene_parts[1], expected_root_names))
#     # -------------------------------------------------------------------------
#     # project = scene_parts[2]

#     # asset_type = scene_parts[6]

#     # scene_type = scene_parts[-2]
#     # if scene_type == 'fx_setup':

#     # LOGGER.debug("scene_type: '{}'".format(scene_type))
#     # 'P:\KABARET_PROJECTS\SeptOn\WORK\banks\Bank\CHARS\Ours\fx_setup\facial'

#     file_name = scene_parts[-1]

#     # Get Core file name ------------------------------------------------------
#     core_file_name = file_name.split('.')[0]
#     LOGGER.debug("core_file_name: '{}'".format(core_file_name))
#     # -------------------------------------------------------------------------

#     # Get Version -------------------------------------------------------------
#     version = ''
#     version_parts = core_file_name.split('=')
#     LOGGER.debug('version_parts: {}'.format(version_parts))
#     # -------------------------------------------------------------------------

#     if version_parts:
#         no_version_core_name = version_parts[-1]

#         LOGGER.debug('no_version_core_name: {}'.format(no_version_core_name))
#         if len(version_parts) > 1:
#             version = version_parts[0]

#     LOGGER.debug("version: '{}'".format(version))
#     # -------------------------------------------------------------------------

#     core_fn_parts = no_version_core_name.split('_')
#     asset = ''

#     LOGGER.debug('core_fn_parts[-1]: {}'.format(core_fn_parts[-1]))
#     LOGGER.debug('core_fn_parts[-2]: {}'.format(core_fn_parts[-2]))

#     if core_fn_parts[-1] == 'anim' and core_fn_parts[-2] == 'for':
#         del core_fn_parts[-1]
#         del core_fn_parts[-1]
#     elif core_fn_parts[-1] in ('mod', 'setup', 'facial'):
#         del core_fn_parts[-1]

#     asset = '_'.join(core_fn_parts)

#     LOGGER.debug('asset: {}'.format(asset))

#     root_project_path = os.path.join(
#         scene_parts[0], os.path.sep, scene_parts[1])
#     if queried_part == 'root':
#         return root_project_path
#     elif queried_part == 'project':
#         return scene_parts[2]
#     elif queried_part == 'scene_type':
#         return scene_parts[-2]
#     elif queried_part == 'asset':
#         return asset
#     elif queried_part == 'asset_type':
#         return scene_parts[6]
#     elif queried_part == 'file_path':
#         return file_path
#     elif queried_part == 'file_name':
#         return file_name
#     elif queried_part == 'version':
#         return version
