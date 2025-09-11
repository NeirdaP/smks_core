import os

from smks_core.src.maya.files.file_paths import (get_normalized_maya_path,
                                                 MAYA_PATH_SEPARATOR)
from smks_core.src.maya.naming_conventions.constants import (
    LENGTH_PUPPET_NAMESPACE)
from smks_core.src.pipe.enums import DataType, FilExtension, DataTypesExtension

from smks_core.src.pipe.api import retrieve_task_type_from_pipe
from smks_core.src.pipe.kabaret.api import (
    retrieve_kabaret_asset_task_data_directory)
from smks_core.src.files.utils import split_path
from smks_core.src.files.versionning import get_latest_file_path_from_directory


LENGTH_PUPPET_FILE_NAME = f'{LENGTH_PUPPET_NAMESPACE}.{FilExtension.MA}'
LENGTH_PUPPET_FILE_PATH = os.path.join('L:', os.path.sep, 'RIGBANK',
                                       LENGTH_PUPPET_NAMESPACE,
                                       LENGTH_PUPPET_FILE_NAME)


SKIN_DATA_EXT = DataTypesExtension.SKIN
SHAPES_DATA_EXT = DataTypesExtension.SHAPES
GUIDES_DATA_EXT = DataTypesExtension.GUIDES
ASSET_STRUCTURE_DATA_EXT = DataTypesExtension.ASSET_STRUCTURE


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
    typed_data_directory = retrieve_kabaret_asset_task_data_directory(asset_data_directory,
                                                                      task_name, data_type)
    return get_item_skin_file_path_from_root(typed_data_directory, item_name)


def get_task_skin_file_path(asset_data_directory, task_name, item_name):
    """Get Skin File Path."""
    return get_task_file_path(asset_data_directory, task_name, DataType.SKIN,
                              item_name)


def get_task_model_file_path(asset_data_directory, task_name, item_name):
    """Get Skin File Path."""
    return get_task_file_path(asset_data_directory, task_name, DataType.MODEL,
                              item_name)


def get_item_task_file_path(asset_data_directory, scene_type, item):
    try:
        node_name = item.nodeName(stripNamespace=True)
    except AttributeError:
        node_name = item.split(':')[-1].split('.')[0]

    task_name = retrieve_task_type_from_pipe()

    if scene_type == DataType.SKIN:
        return get_task_skin_file_path(asset_data_directory, task_name,
                                       node_name)
    elif scene_type == DataType.MODEL:
        return get_task_model_file_path(asset_data_directory, task_name,
                                        node_name)


def get_default_file_path(asset_data_directory, scene_type: DataType,
                          version='VALID', item=None, versioned=False):
    """Get Default File Path."""
    current_task_name = retrieve_task_type_from_pipe()

    facial_directory_path = None
    if scene_type == DataType.FACIAL:
        from smks_core.src.pipe.kabaret.burrow.directories import (
            get_facial_file_path)
        from smks_core.src.pipe.kabaret.burrow.tasks import (
            retrieve_current_burrow_task)
        current_task = retrieve_current_burrow_task()
        facial_directory_path = get_facial_file_path(current_task)

    file_path = get_file_path_from_settings(
            asset_data_directory, item, versioned, scene_type,
            current_task_name, facial_directory_path=facial_directory_path)
    return get_normalized_maya_path(file_path)


def get_default_versioned_file_path(asset_data_directory, scene_type,
                                    version='VALID', item=None):
    return get_default_file_path(asset_data_directory, scene_type, version,
                                 item, versioned=True)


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
    return get_latest_file_path_from_directory(item_directory, ext)


def get_file_path_from_settings(asset_data_directory, item, versioned,
                                scene_type, current_task_name,
                                facial_directory_path=None) -> str:
    """

    Args:
        asset_data_directory:
        item:
        versioned:
        scene_type:
        current_task_name:
        facial_directory_path:

    Returns:
        Directory path (example: )

    """
    if item or versioned:
        item_task_file_path = get_item_task_file_path(asset_data_directory,
                                                      scene_type, item)
        return item_task_file_path

    if current_task_name == scene_type:
        return asset_data_directory

    elif scene_type == DataType.SHAPES:
        raise NotImplementedError('PLease use '
                                  'file_paths.get_shapes_file_path() '
                                  'function instead.')
        # return get_shapes_file_path(current_task_name)

    directory_path = asset_data_directory.replace(current_task_name,
                                                  scene_type)
    if scene_type == DataType.FACIAL:
        if not facial_directory_path:
            raise ValueError(f'Expected a facial_directory_path, '
                             f'got: {facial_directory_path}')
        directory_path = facial_directory_path

    return directory_path


def split_maya_path(file_path):
    """
    split_path.

    Return a list of split path parts whatever separator has been provided.
    """
    return split_path(file_path, separators=[MAYA_PATH_SEPARATOR, '\\'])
