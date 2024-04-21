import os

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions import LENGTH_PUPPET_NAMESPACE
from smks_core.maya.paths import get_normalized_maya_path
from smks_core.pipe.directories import (get_asset_data_directory,
                                        _get_typed_data_directory,
                                        )
from smks_core.pipe.kabaret.burrow import get_current_task
from smks_core.pipe.kabaret.burrow.directories import get_facial_file_path
from smks_core.pipe.kabaret.burrow.tasks import (get_task_name,
                                                 get_path_basename_from_task, )
from smks_core.pipe.config import (DataTypes, FilExtensions,
                                   DataTypesExtensions,
                                   SkinActions, )
from smks_core.pipe.versioning import (get_latest_version, DEFAULT_VERSION,
                                       increment_path, )

LENGTH_PUPPET_FILE_NAME = f'{LENGTH_PUPPET_NAMESPACE}.{FilExtensions.MA}'
LENGTH_PUPPET_FILE_PATH = os.path.join('L:', os.path.sep, 'RIGBANK',
                                       LENGTH_PUPPET_NAMESPACE,
                                       LENGTH_PUPPET_FILE_NAME)


SKIN_DATA_EXT = DataTypesExtensions.SKIN
SHAPES_DATA_EXT = DataTypesExtensions.SHAPES
GUIDES_DATA_EXT = DataTypesExtensions.GUIDES
ASSET_STRUCTURE_DATA_EXT = DataTypesExtensions.ASSET_STRUCTURE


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

    item_skin_export_path = os.path.join(root_path, basename)
    return item_skin_export_path


def get_task_guides_file_path():
    """Get Guides Matrix File Path."""
    asset_data_directory = get_asset_data_directory()
    guides_data_path = os.path.join(asset_data_directory,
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


def get_item_task_file_path(asset_data_directory, scene_type, item):
    try:
        node_name = item.nodeName(stripNamespace=True)
    except AttributeError:
        node_name = item.split(':')[-1].split('.')[0]

    current_task = get_current_task()
    task_name = get_task_name(current_task)

    if scene_type == DataTypes.SKIN:
        return get_task_skin_file_path(asset_data_directory, task_name,
                                       node_name)
    elif scene_type == DataTypes.MODEL:
        return get_task_model_file_path(asset_data_directory, task_name,
                                        node_name)


def get_default_file_path(asset_data_directory, scene_type: DataTypes,
                          version='VALID', item=None, versioned=False):
    """Get Default File Path."""
    LOGGER.info(f"get_default_file_path('{scene_type}', version='{version}', "
                f"item='{item}', versioned={versioned})")
    LOGGER.info(f'asset_data_directory: {asset_data_directory}')

    current_task = get_current_task()
    LOGGER.info(f'current_task: {current_task}')

    current_task_name = get_task_name(current_task)
    LOGGER.info(f'current_task_name: {current_task_name}')

    directory_path = get_file_path_from_settings(asset_data_directory,
                                                 item, versioned,
                                                 scene_type, current_task,
                                                 current_task_name)
    file_name = get_file_name_from_settings(scene_type, version, current_task,
                                            current_task_name)
    file_path = os.path.join(directory_path, file_name)
    return get_normalized_maya_path(file_path)


def get_default_versioned_file_path(asset_data_directory, scene_type,
                                    version='VALID', item=None):
    LOGGER.info(f'scene_type: {scene_type}')
    LOGGER.info(f'version: {version}')
    LOGGER.info(f'item: {item}')
    return get_default_file_path(asset_data_directory, scene_type, version,
                                 item, versioned=True)


def get_file_name_from_settings(scene_type, version, current_task,
                                current_task_name):
    """

    Args:
        scene_type:
        version:
        current_task:
        current_task_name:

    Returns:
        File name (example 001.xml)

    """
    current_file_name = get_path_basename_from_task(current_task)
    file_name = current_file_name.replace(current_task_name, scene_type)
    valid_prefix = f'{version}=' if version else ''
    if valid_prefix not in file_name:
        file_name = f'{valid_prefix}{file_name}'
    LOGGER.info(f'file_name: {file_name}')
    return file_name


def get_shapes_file_path(scene_type):
    """Get shapes file path."""
    asset = get_scene_info('asset')
    return os.path.join(get_user_file_path(), asset, 'shapes_data',
                        f'{scene_type}_shapes_data_export.json')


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
    typed_data_directory = _get_typed_data_directory(asset_data_directory,
                                                     task_name, data_type)
    return get_item_skin_file_path_from_root(typed_data_directory, item_name)


def get_latest_file_path_from_directory(directory_path, ext):
    latest_version = get_latest_version(directory_path, ext)
    LOGGER.info(f'latest_version: {latest_version}')
    if latest_version is None:
        latest_version = '{:0>3}'.format(1)
    file_name = f'{latest_version}.{ext}'
    latest_file_path = os.path.join(directory_path, file_name)
    LOGGER.info(f'latest_file_path: {latest_file_path}')
    return latest_file_path


def get_file_path_from_settings(asset_data_directory, item, versioned,
                                scene_type, current_task,
                                current_task_name) -> str:
    """

    Args:
        asset_data_directory:
        item:
        versioned:
        scene_type:
        current_task:
        current_task_name:

    Returns:
        Directory path (example: )

    """
    if item or versioned:
        item_task_file_path = get_item_task_file_path(asset_data_directory,
                                                      scene_type, item)
        LOGGER.info(f'Returning item_task_file_path: {item_task_file_path}')
        return item_task_file_path

    if current_task_name == scene_type:
        LOGGER.info(f'current_scene_type == scene_type, returning '
                    f'asset_data_directory: {asset_data_directory}')
        return asset_data_directory

    elif scene_type == DataTypes.SHAPES:
        LOGGER.info(f'current_scene_type == {DataTypes.SHAPES}, returning '
                    f'shapes_file_path...')
        raise NotImplementedError('PLease use file_paths.get_shapes_file_path() '
                                  'function instead.')
        # return get_shapes_file_path(current_task_name)

    directory_path = asset_data_directory.replace(current_task_name, scene_type)
    if scene_type == DataTypes.FACIAL:
        directory_path = get_facial_file_path(current_task)

    LOGGER.info(f'directory_path: {directory_path}')
    return directory_path


def get_incremented_file_path_from_settings(asset_data_directory, scene_type, item,
                                            action, incremental_export):
    # file_path = get_default_file_path(asset_data_directory, scene_type,
    #                                   item=item)
    asset_data_directory = get_asset_data_directory()
    typed_data_directory = _get_typed_data_directory(asset_data_directory,
                                                     task_name, data_type)
    return init_directory(typed_data_directory)

    file_path = get_latest_file_path_from_directory(directory, ext)

    if action == SkinActions.EXPORT and incremental_export:
        file_path = increment_path(file_path)

    return file_path
