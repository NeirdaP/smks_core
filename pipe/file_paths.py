import os
from glob import glob

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions import LENGTH_PUPPET_NAMESPACE
from smks_core.maya.paths import get_normalized_maya_path, MAYA_PATH_SEPARATOR


from smks_core.pipe.config import (DataType, FilExtension,
                                   DataTypesExtension, SkinAction)
from smks_core.pipe.directories import (get_asset_data_directory,
                                        get_typed_data_directory,
                                        init_directory)
from smks_core.pipe.tools import get_task_name
from smks_core.pipe.versioning import (get_latest_version,
                                       get_incremented_version,
                                       get_sorted_file_names,
                                       get_three_digits_number)
from smks_core.python.lists import print_list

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
    typed_data_directory = get_typed_data_directory(asset_data_directory,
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

    task_name = get_task_name()

    if scene_type == DataType.SKIN:
        return get_task_skin_file_path(asset_data_directory, task_name,
                                       node_name)
    elif scene_type == DataType.MODEL:
        return get_task_model_file_path(asset_data_directory, task_name,
                                        node_name)


def get_default_file_path(asset_data_directory, scene_type: DataType,
                          version='VALID', item=None, versioned=False):
    """Get Default File Path."""
    LOGGER.info(f"get_default_file_path('{scene_type}', version='{version}', "
                f"item='{item}', versioned={versioned})")
    LOGGER.info(f'asset_data_directory: {asset_data_directory}')

    current_task_name = get_task_name()
    LOGGER.info(f'current_task_name: {current_task_name}')

    facial_directory_path = None
    if scene_type == DataType.FACIAL:
        from smks_core.pipe.kabaret.burrow.directories import (
            get_facial_file_path)
        from smks_core.pipe.kabaret.burrow.tasks.get import (
            get_current_burrow_task)
        current_task = get_current_burrow_task()
        LOGGER.info(f'current_task: {current_task}')
        facial_directory_path = get_facial_file_path(current_task)

    file_path = get_file_path_from_settings(
            asset_data_directory, item, versioned, scene_type,
            current_task_name, facial_directory_path=facial_directory_path)
    return get_normalized_maya_path(file_path)


def get_default_versioned_file_path(asset_data_directory, scene_type,
                                    version='VALID', item=None):
    LOGGER.info(f'asset_data_directory: {asset_data_directory}')
    LOGGER.info(f'scene_type: {scene_type}')
    LOGGER.info(f'version: {version}')
    LOGGER.info(f'item: {item}')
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
    LOGGER.info(f'item_directory: {item_directory}')

    # latest_version = get_latest_version(item_directory, ext)
    # if latest_version is None:
    #     latest_version = DEFAULT_VERSION
    #
    # file_name = '.'.join([latest_version, ext])
    # item_skin_export_path = os.path.join(item_directory, file_name)
    # return item_skin_export_path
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
        LOGGER.info(f'Returning item_task_file_path: {item_task_file_path}')
        return item_task_file_path

    if current_task_name == scene_type:
        LOGGER.info(f'current_scene_type == scene_type, returning '
                    f'asset_data_directory: {asset_data_directory}')
        return asset_data_directory

    elif scene_type == DataType.SHAPES:
        LOGGER.info(f'current_scene_type == {DataType.SHAPES}, returning '
                    f'shapes_file_path...')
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

    LOGGER.info(f'directory_path: {directory_path}')
    return directory_path


def increment_file_path(file_path: str):
    """
    :param file_path: Input file path
    (should constrain a digit versioning in the tail)
    :return: file_path where digit version has been incremented
    :rtype: str
    """
    head, tail = os.path.split(file_path)
    # Get version from tail
    version, ext = os.path.splitext(tail)
    # Increment tail
    incremented_tail = f'{get_incremented_version(version)}{ext}'
    # return incremented path
    return os.path.join(head, incremented_tail)


def get_files_from_directory(directory_path: str, ext: str) -> list:
    """
    Args:
        directory_path: path to a directory
        ext: file extension

    Returns:
        All files within the specified directory_path with the
        specified extension.
    """
    return glob(f'{directory_path}/*.{ext}')


def get_file_name_from_file_path(file_path: str) -> str:
    """
    Args:
        file_path: 'C:/folder/file001.jpg'

    Returns:
        'file001'
    """
    base_name = os.path.basename(file_path)
    return os.path.splitext(base_name)[0]


def get_file_names_from_file_paths(file_paths: list) -> list:
    """
    Get rid of dir_names to keep only file name and then keep only file
    name body and remove extension.
    Args:
        file_paths: ['C:/folder/file001.jpg', 'C:/folder/file002.jpg']

    Returns:
        ['file001', 'file002']

    """
    return [get_file_name_from_file_path(_) for _ in file_paths]


def get_file_path_from_file_name(file_paths: list, file_name: str) -> str:
    """

    Args:
        file_paths str: ['C:/folder/file001.jpg', 'C:/folder/file002.jpg']
        file_name str: 'file002'

    Returns str: 'C:/folder/file002.jpg'

    """
    found_file_paths = []
    for file_path in file_paths:
        tmp_file_name = get_file_name_from_file_path(file_path)
        if file_name == tmp_file_name:
            found_file_paths.append(file_path)
    matches = len(found_file_paths)
    assert matches == 1, (f'Expected only one match for file_name {file_name},'
                          f' got {matches}: {file_paths}')
    return found_file_paths[0]


def get_latest_file_name_from_directory(directory_path: str, ext: str):
    """
    Last sorted file_path from given directory_path with given file extension.
    Args:
        directory_path: 'C:/folder'
        ext: 'jpg'

    Returns: 'file003'
    """
    file_paths = get_files_from_directory(directory_path, ext)
    print_list(file_paths, 'file_paths')
    file_names = get_file_names_from_file_paths(file_paths)
    print_list(file_names, 'file_names')
    sorted_file_names = get_sorted_file_names(file_names)
    print_list(sorted_file_names, 'sorted_file_names')
    latest_file_name = get_latest_version(sorted_file_names)
    LOGGER.info(f'latest_file_name: {latest_file_name}')
    return latest_file_name


def get_latest_file_path_from_directory(directory_path: str, ext: str):
    """
    Last sorted file_path from given directory_path with given file extension.
    Args:
        directory_path: 'C:/folder'
        ext: 'jpg'

    Returns: 'C:/folder/file003.jpg'
    """
    assert isinstance(ext, str), ('Expected an extension of type str, got: '
                                  f'{ext} of type (type: {type(ext)})')
    latest_file_name = get_latest_file_name_from_directory(directory_path, ext)
    # LOGGER.info(f'latest_file_name: {latest_file_name}')
    if latest_file_name is None:
        latest_file_name = get_three_digits_number(1)
    latest_file_path = os.path.join(directory_path,
                                    f'{latest_file_name}.{ext}')
    # LOGGER.info(f'latest_file_path: {latest_file_path}')
    return latest_file_path


def get_incremented_file_path(directory_path: str, ext: str):
    """
    Args:
        directory_path (str): directory path.
        ext (str): extension without dot ('json').

    Returns: <directory>/<file_name>.<ext>
    """
    file_paths = get_files_from_directory(directory_path, ext)
    file_names = get_file_names_from_file_paths(file_paths)
    sorted_file_names = get_sorted_file_names(file_names)
    new_version = get_three_digits_number(len(sorted_file_names) + 1)
    incremented_file_path = os.path.join(directory_path, f'{new_version}.{ext}')
    return incremented_file_path


def get_incremented_file_path_from_settings(asset_data_directory, scene_type,
                                            item, action, incremental_export):
    # file_path = get_default_file_path(asset_data_directory, scene_type,
    #                                   item=item)
    asset_data_directory = get_asset_data_directory()
    typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                    task_name, data_type)
    return init_directory(typed_data_directory)

    file_path = get_latest_file_path_from_directory(directory, ext)

    if action == SkinAction.EXPORT and incremental_export:
        file_path = increment_file_path(file_path)

    return file_path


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
