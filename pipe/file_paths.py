import os
import re
from glob import glob
from pathlib import Path
from typing import List, Union

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.constants import LENGTH_PUPPET_NAMESPACE
from smks_core.maya.files.file_paths import get_normalized_maya_path, MAYA_PATH_SEPARATOR


from smks_core.pipe.config import (DataType, FilExtension, DataTypesExtension)
from smks_core.pipe.directories import get_typed_data_directory
from smks_core.pipe.tools import get_task_name
from smks_core.pipe.versioning import (get_latest_version,
                                       get_incremented_version,
                                       get_sorted_file_names,
                                       get_three_digits_number)
from smks_core.python.strings import get_digit_sequences_from_string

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


def split_digit_sequences(input_string: str) -> List[Union[str, int]]:
    """
    Splits the input string into a list containing non-digit parts and digit
    sequences.
    Digit sequences are converted to integers while non-digit parts remain as
    strings.

    Parameters:
    input_string (str): The string to be split.

    Returns:
    list: A list where each digit sequence is an integer and each non-digit
    part is a string.

    Example:
    >>> split_digit_sequences("apple123banana45cherry6")
    ['apple', 123, 'banana', 45, 'cherry', 6]
    """
    # Regular expression to split on digit sequences
    parts = re.split(r'(\d+)', input_string)

    # Convert digit sequences to integers
    result = [int(part) if part.isdigit() else part for part in parts]

    return result


def get_digit_indices(elements_list: List[Union[str, int]]) -> list:
    """
    Returns the indices of all elements in the list that are digit sequences.

    Parameters:
    elements_list (list): The list containing mixed elements, including strings
    and digit sequences.

    Returns:
    list: A list of indices where the elements are digit sequences.

    Example:
    >>> get_digit_indices(['apple', '123', 'banana', '456', 'cherry', '789'])
    [1, 3, 5]
    """
    return [i for i, part in enumerate(elements_list) if isinstance(part, int)]


def rebuild_file_name(parts_list: List[Union[str, int]]) -> str:
    """
    Rebuilds a string from a list containing strings and integers.

    Parameters:
    parts_list (list): The list containing strings and integers.

    Returns:
    str: The reconstructed string.

    Example:
    >>> rebuild_file_name(['apple', 123, 'banana', 45, 'cherry', 6])
    'apple123banana45cherry6'
    """
    return ''.join(str(part) for part in parts_list)


def get_version_from_name_parts_and_digit_sequence(name_parts, digit_indices):
    LOGGER.info(f'name_parts: {name_parts}')
    LOGGER.info(f'digit_indices: {digit_indices}')
    digit_sequences = [name_parts[i] for i in digit_indices]
    amount = len(digit_sequences)
    assert amount == 1, ('Expected only one digit sequence in the file name, '
                         f'got {amount}: {digit_sequences}.')
    print('LOL')
    LOGGER.info(f'digit_sequences: {digit_sequences}')
    if not digit_sequences:
        return 0
    else:
        return digit_sequences[0]


def increment_file_name(file_name: str, digit_only: bool=True) -> str:
    name_parts = split_digit_sequences(file_name)
    digit_indices = get_digit_indices(name_parts)
    LOGGER.info(f'digit_indices: {digit_indices}')
    version = get_version_from_name_parts_and_digit_sequence(name_parts,
                                                             digit_indices)
    LOGGER.info(f'version: {version}')
    incremented_version = get_incremented_version(version)
    if digit_only:
        return incremented_version

    name_parts[digit_indices[0]] = incremented_version
    return rebuild_file_name(name_parts)


def increment_file_path(file_path: Path, file_suffix: str=None) -> Path:
    """

    Args:
        file_path: Input file path
        file_suffix: optional file suffix (before extension). If None,
        the incremented file name will only contain digits.

    Returns:
        file path where digit version has been incremented
    """
    head, tail = os.path.split(file_path)

    file_name, ext = os.path.splitext(tail)
    assert ext.startswith('.')
    ext = ext[1:]
    incremented_file_path = get_incremented_file_path(directory_path=head,
                                                      ext=ext,
                                                      file_suffix=file_suffix)
    # incremented_file_name = increment_file_name(file_name,
    #                                             digit_only=file_suffix)
    #
    # incremented_file_path = Path(head, f'{incremented_file_name}{ext}')
    return incremented_file_path


def get_files_from_directory(directory_path: str, ext: str) -> list:
    """
    Args:
        directory_path: path to a directory
        ext: file extension

    Returns:
        All files within the specified directory_path with the
        specified extension.
    """
    if not ext.startswith('.'):
        ext = f'.{ext}'
    return glob(f'{directory_path}/*{ext}')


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


def get_latest_file_name_from_directory(directory_path: str, ext: str) -> str:
    """
    Last sorted file_path from given directory_path with given file extension.
    Args:
        directory_path: 'C:/folder'
        ext: 'jpg'

    Returns: 'file003'
    """
    file_paths = get_files_from_directory(directory_path, ext)
    file_names = get_file_names_from_file_paths(file_paths)
    sorted_file_names = get_sorted_file_names(file_names)
    latest_file_name = get_latest_version(sorted_file_names)
    return latest_file_name


def get_latest_file_path_from_directory(directory_path: str, ext: str) -> Path:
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
    if latest_file_name is None:
        latest_file_name = get_three_digits_number(1)
    LOGGER.info(f'latest_file_name: {latest_file_name}')

    latest_file_path = Path(directory_path, f'{latest_file_name}.{ext}')
    LOGGER.info(f'latest_file_path: {latest_file_path}')
    return latest_file_path


def get_version_from_file_name(file_name: str) -> int:
    digit_sequences = get_digit_sequences_from_string(file_name)
    if len(digit_sequences) > 2:
        raise ValueError(f'Expected only one digit sequence in file name, '
                         f'got: {digit_sequences}')
    LOGGER.info(f'digit_sequences: {digit_sequences}')
    if not digit_sequences:
        LOGGER.warning(f'No digit sequence could be identified from: '
                       f'{file_name}, returning version 0.')
        return 0
    else:
        return int(digit_sequences[0])


def get_sorted_digit_versions(sorted_file_names: list) -> list:
    sorted_versions = []
    for file_name in sorted_file_names:
        version = get_version_from_file_name(file_name)
        LOGGER.info(f'version: {version}')
        sorted_versions.append(version)
    return sorted_versions


def get_incremented_file_path(directory_path: str, ext: str,
                              file_suffix: str=None) -> Path:
    """
    Args:
        directory_path (str): directory path.
        ext (str): extension without dot ('json').
        file_suffix (str): optional file suffix (before extension)

    Returns: <directory>/<file_name><file_suffix>.<ext>
    """
    LOGGER.info(f'directory_path: {directory_path}')
    file_paths = get_files_from_directory(directory_path, ext)
    LOGGER.info(f'file_paths: {file_paths}')

    file_names = get_file_names_from_file_paths(file_paths)
    LOGGER.info(f'file_names: {file_names}')
    sorted_file_names = get_sorted_file_names(file_names)
    LOGGER.info(f'sorted_file_names: {sorted_file_names}')
    sorted_digit_versions = get_sorted_digit_versions(sorted_file_names)
    LOGGER.info(f'sorted_digit_versions: {sorted_digit_versions}')
    # new_version = get_three_digits_number(sorted_digit_versions[-1] + 1)

    # increment_file_name()
    if not sorted_digit_versions:
        last_version = 0
    else:
        last_version = sorted_digit_versions[-1]

    incremented_version = get_incremented_version(last_version)
    LOGGER.info(f'incremented_version: {incremented_version}')
    if file_suffix:
        # add optional file suffix between digit and extension
        incremented_version = f'{incremented_version}_{file_suffix}'
    incremented_file_path = os.path.join(directory_path,
                                         f'{incremented_version}.{ext}')
    LOGGER.info(f'incremented_file_path: {incremented_file_path}')

    return Path(incremented_file_path)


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
