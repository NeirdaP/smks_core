import os
import tempfile

from smks_core.logging import LOGGER
from smks_core.maya.paths import get_maya_path, MAYA_PATH_SEPARATOR
from smks_core.maya.pymel_tools import get_pymel_item
from smks_core.maya.naming_conventions import LENGTH_PUPPET_NAMESPACE
from smks_core.pipe.kabaret.burrow.directories import (
    get_best_asset_data_directory, get_facial_file_path,
    get_user_directory_from_project, )
from smks_core.pipe.kabaret.burrow.projects import get_project_from_task
from smks_core.pipe.kabaret.burrow.tasks import (get_path_basename_from_task,
                                                 get_current_task,
                                                 get_task_name,
                                                 get_maya_task_path,
                                                 get_current_task_name, )
from smks_core.pipe.path_tools import DataTypes
from smks_core.pipe.versioning import get_latest_version, DEFAULT_VERSION
from smks_core.python import get_current_user


class FilExtensions:
    XML = 'xml'
    JSON = 'json'
    MA = 'ma'
    MAYA_ASCII = 'ma'
    OBJ = 'obj'


SKIN_DATA_EXT = FilExtensions.XML
ASSET_STRUCTURE_DATA_EXT = FilExtensions.JSON
GUIDES_DATA_EXT = FilExtensions.JSON
SHAPES_DATA_EXT = FilExtensions.JSON


LENGTH_PUPPET_FILE_NAME = f'{LENGTH_PUPPET_NAMESPACE}.{FilExtensions.MA}'
LENGTH_PUPPET_FILE_PATH = os.path.join('L:',
                                       os.path.sep,
                                       'RIGBANK',
                                       LENGTH_PUPPET_NAMESPACE,
                                       LENGTH_PUPPET_FILE_NAME)
USER_DIRECTORY = tempfile.gettempdir()
OBJ_EXPORT_PATH = os.path.join(USER_DIRECTORY, 'obj_export')


def get_default_user_path():
    return os.path.normpath(os.path.expanduser("~"))


def get_asset_data_directory():
    """

    Returns:
        Root directory where all the task data can be exported or imported from
        (example: 'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources').
    """
    try:
        LOGGER.info(f'Trying to get best data directory from burrow...')
        data_directory = get_best_asset_data_directory()
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.info(f'Returning default user_path instead...')
        data_directory = get_default_user_path()
    LOGGER.info(f'data_directory: {data_directory}')
    return data_directory


def get_task_data_directory(asset_data_directory: str, task_name: str):
    """
    Args:
        asset_data_directory (str): asset data directory path (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources')
        task_name (str): task name (examples: 'Rig', 'Facial').

    Returns (str):
        asset skin data directory (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig').
    """

    asset_skin_export_directory = os.path.join(asset_data_directory, task_name)
    LOGGER.info(f'asset_skin_export_directory: {asset_skin_export_directory}')
    return asset_skin_export_directory


def get_typed_data_directory(asset_data_directory: str, task_name: str,
                             data_type: str):
    """
    Args:
        asset_data_directory: (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources').
        task_name: (example: 'Rig')
        data_type: (example: 'skin', 'asset_structure', 'shapes').

    Returns:
        (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig/skin').

    """
    task_data_directory = get_task_data_directory(asset_data_directory,
                                                  task_name)
    typed_data_directory = os.path.join(task_data_directory, data_type)
    LOGGER.info(f'typed_data_directory: {typed_data_directory}')
    return typed_data_directory


def get_item_skin_file_path_from_root(typed_data_directory, item,
                                      ext=SKIN_DATA_EXT):
    """
    Args:
        typed_data_directory (str): root path (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig/skin')
        item (str): file name (item_name)
        ext (str): file extension ('jpg', 'json', 'xml')

    Returns (str):
        Computed path such as: 'root_path/item.ext'
    """
    item_directory = os.path.join(typed_data_directory, item)
    LOGGER.info(f'item_directory: {item_directory}')

    latest_version = get_latest_version(item_directory, ext)
    if latest_version is None:
        latest_version = DEFAULT_VERSION

    file_name = '.'.join([latest_version, ext])
    item_skin_export_path = os.path.join(item_directory, file_name)
    return item_skin_export_path


def get_task_file_path(asset_data_directory: str, task_name: str,
                       data_type: str, item_name: str) -> str:
    """
    Args:
        asset_data_directory (str): asset data directory path (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources')
        task_name: 'Rig'
        data_type: 'skin', 'asset_structure'
        item_name: 'body_msh'

    Returns:
        File path based on given task, sub_folder and item_name.
    """
    typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                    task_name, data_type)
    return get_item_skin_file_path_from_root(typed_data_directory, item_name)


def get_item_skin_export_file_path_from_task(asset_data_directory: str,
                                             task_name: str, data_type: str,
                                             item: object, ext=SKIN_DATA_EXT):
    """
    Args:
        asset_data_directory (str): (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources')
        task_name (str): (example: 'Rig')
        data_type (str): (example: 'skin', 'asset_structure', 'shapes',
        'guides')
        item (str, object): item name or pymel instance
        ext: (examples: 'json', 'xml')

    Returns:
        skin data file path based on given data_directory, task_name,
        item_name and extension (example:
        'M:/KABARET_PROJECTS/JOBS/ASSETS/CHARS/generic02/sources/Rig/skin
        /body_msh/001.json')
    """
    typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                    task_name, data_type)
    LOGGER.info(f'typed_data_directory: {typed_data_directory}')

    item = get_pymel_item(item)

    node_name = item.nodeName(stripNamespace=True)
    item_skin_export_directory = os.path.join(typed_data_directory, node_name)
    latest_version = get_latest_version(item_skin_export_directory, ext)
    if latest_version is None:
        latest_version = '{:0>3}'.format(1)
    file_name = f'{latest_version}.{ext}'
    LOGGER.info(f'file_name: {file_name}')
    item_skin_export_path = os.path.join(item_skin_export_directory, file_name)
    LOGGER.info(f'item_skin_export_path: {item_skin_export_path}')
    return item_skin_export_path

def get_skin_data_directory(asset_data_directory: str, task_name: str,
                            data_type=DataTypes.SKIN):
    task_data_directory = get_task_data_directory(asset_data_directory,
                                                  task_name)
    return os.path.join(task_data_directory, data_type)


def get_task_skin_file_path(asset_data_directory, task_name, item_name):
    """Get Skin File Path."""
    return get_task_file_path(asset_data_directory, task_name, DataTypes.SKIN,
                              item_name)


def get_task_model_file_path(asset_data_directory, task_name, item_name):
    """Get Skin File Path."""
    return get_task_file_path(asset_data_directory, task_name, DataTypes.MODEL,
                              item_name)


def get_asset_guides_file_path_from_root(root_path, ext=GUIDES_DATA_EXT):
    """
    :return: guides data export file path located in asset/sources
    :rtype: str
    """
    latest_version = get_latest_version(root_path, ext)
    if latest_version is None:
        latest_version = DEFAULT_VERSION

    basename = '.'.join([latest_version, ext])

    item_skin_export_path = os.path.join(root_path)
    return item_skin_export_path


def get_task_guides_file_path(task=None):
    """Get Guides Matrix File Path."""
    guides_data_path = os.path.join(get_task_data_directory(task),
                                    DataTypes.GUIDES)
    return get_asset_guides_file_path_from_root(guides_data_path,
                                                ext=GUIDES_DATA_EXT)


def get_asset_shapes_file_path_from_root(root_path, ext=SHAPES_DATA_EXT):
    """
    :return: shapes data export file path located in asset/sources
    :rtype: str
    """
    # dirname = os.path.join(root_path, asset_name)
    # LOGGER.info('dirname: {}'.format(dirname))

    latest_version = get_latest_version(root_path, ext)
    if latest_version is None:
        latest_version = DEFAULT_VERSION

    basename = '.'.join([latest_version, ext])

    item_shape_export_path = os.path.join(root_path)
    return item_shape_export_path


def get_task_shapes_file_path(task=None):
    """

    Args:
        task:

    Returns:

    """
    task_directory = get_task_data_directory(task)
    LOGGER.info(f'task_directory: {task_directory}')
    shapes_data_path = os.path.join(task_directory, DataTypes.SHAPES)
    asset_shapes_file_path = get_asset_shapes_file_path_from_root(
        shapes_data_path, ext=GUIDES_DATA_EXT)
    LOGGER.info(f'asset_shapes_file_path: {asset_shapes_file_path}')
    return asset_shapes_file_path


def get_task_asset_structure_file_path(task=None,
                                       folder=DataTypes.ASSET_STRUCTURE,
                                       ext=ASSET_STRUCTURE_DATA_EXT) -> str:
    """
    :param task: optional Kabaret task instance. If None, current task will
    be used by default.
    :param folder: asset structure data folder name (str).
    :param ext: asset structure data file extension (str).
    :return: default directory where Asset Structure data should be exported
    based on the current Kabaret asset instance.
    """
    default_directory = os.path.join(get_task_data_directory(task), folder)
    return get_asset_guides_file_path_from_root(default_directory, ext=ext)


def get_shapes_file_path(scene_type):
    """Get shapes file path."""
    asset = get_scene_info('asset')
    return os.path.join(get_user_file_path(), asset, 'shapes_data',
                        f'{scene_type}_shapes_data_export.json')

def get_item_task_file_path(asset_data_directory, scene_type, item):
    try:
        node_name = item.nodeName(stripNamespace=True)
    except AttributeError:
        node_name = item.split(':')[-1].split('.')[0]

    current_task = get_current_task()
    task_name = get_task_name(current_task)

    if scene_type == DataTypes.SKIN:
        return get_task_skin_file_path(asset_data_directory,
                                       task_name, node_name)
    elif scene_type == DataTypes.MODEL:
        return get_task_model_file_path(asset_data_directory,
                                        task_name, node_name)

def get_default_file_path(asset_data_directory, scene_type, version='VALID', item=None,
                          versioned=False):
    """Get Default File Path."""
    LOGGER.info(f"get_default_file_path('{scene_type}', version='{version}', "
                f"item='{item}', versioned={versioned})")
    LOGGER.info(f'asset_data_directory: {asset_data_directory}')

    if item:
        item_task_file_path = get_item_task_file_path(asset_data_directory,
                                                      scene_type, item)
        LOGGER.info(f'Returning item_task_file_path: {item_task_file_path}')
        return item_task_file_path

    # get current_scene_type --------------------------------------------------
    current_task = get_current_task()
    current_task_name = get_current_task_name()
    LOGGER.info(f'current_task_name: {current_task_name}')
    if current_task_name == scene_type:
        LOGGER.info(f'current_scene_type == scene_type, returning root_path:'
                    f' {asset_data_directory}')
        return asset_data_directory

    elif scene_type == DataTypes.SHAPES:
        LOGGER.info(f'current_scene_type == {DataTypes.SHAPES}, returning '
                    f'shapes_file_path...')
        return get_shapes_file_path(current_task_name)

    file_path = asset_data_directory.replace(current_task_name, scene_type)
    if scene_type == DataTypes.FACIAL:
        file_path = get_facial_file_path(current_task)
    LOGGER.info(f'file_path: {file_path}')

    current_file_name = get_path_basename_from_task(current_task)
    file_name = current_file_name.replace(current_task_name, scene_type)
    valid_prefix = f'{version}=' if version else ''
    if valid_prefix not in file_name:
        file_name = f'{valid_prefix}{file_name}'
    LOGGER.info(f'file_name: {file_name}')

    dir_path = get_maya_path(file_path)
    LOGGER.info(f'dir_path: {dir_path}')

    # Compute full_path -------------------------------------------------------
    if versioned:
        assert item is not None, f'Expected item, got: {item}.'
        full_path = MAYA_PATH_SEPARATOR.join([dir_path, node_name, file_name])
    else:
        full_path = MAYA_PATH_SEPARATOR.join([dir_path, file_name])
    # -------------------------------------------------------------------------
    LOGGER.info(f'full_path: {full_path}')

    norm_path = os.path.normpath(full_path)
    LOGGER.info(f'norm_path: {norm_path}')

    return get_maya_path(norm_path)


def get_default_versioned_file_path(asset_data_directory, scene_type,
                                    version='VALID', item=None):
    LOGGER.info(f'scene_type: {scene_type}')
    LOGGER.info(f'version: {version}')
    LOGGER.info(f'item: {item}')
    return get_default_file_path(asset_data_directory, scene_type, version,
                                 item, versioned=True)


def get_root_path(current_task):
    if not current_task:
        return get_default_user_path()
    try:
        root_path = get_maya_task_path(current_task)
        LOGGER.info(f'root_path: {root_path}')
    except AttributeError:
        project = get_project_from_task(current_task)
        user = get_current_user()
        LOGGER.info(f'user: {user}')
        # Use project_user_path ass root_path
        root_path = get_user_directory_from_project(project, user=user)
        LOGGER.info(f'root_path: {root_path}')
    return root_path
