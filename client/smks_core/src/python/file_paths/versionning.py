import os
from pathlib import Path
from typing import List, Union

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.file_paths.getters import (get_files_from_directory,
                                                     get_file_names_from_file_paths,
                                                     get_sorted_file_names)
from smks_core.src.python.strings import (get_digit_sequences_from_string,
                                          split_digit_sequences)


# region Public Functions
def get_incremented_file_path(directory_path: Path, ext: str,
                              file_suffix: str=None) -> Path:
    """
    Args:
        directory_path (str): directory path.
        ext (str): extension without dot ('json').
        file_suffix (str): optional file suffix (before extension)

    Returns: <directory>/<file_name><file_suffix>.<ext>
    """
    file_paths = get_files_from_directory(directory_path, ext)

    file_names = get_file_names_from_file_paths(file_paths)
    sorted_file_names = get_sorted_file_names(file_names)
    sorted_digit_versions = _get_sorted_digit_versions(sorted_file_names)

    if not sorted_digit_versions:
        last_version = 0
    else:
        last_version = sorted_digit_versions[-1]

    incremented_version = _get_incremented_version(last_version)
    if file_suffix:
        # add optional file suffix between digit and extension
        incremented_version = f'{incremented_version}_{file_suffix}'
    incremented_file_path = os.path.join(directory_path,
                                         f'{incremented_version}.{ext}')

    return Path(incremented_file_path)


def get_latest_file_path_from_directory(directory_path: Path,
                                        ext: str) -> Path:
    """
    Last sorted file_path from given directory_path with given file extension.
    Args:
        directory_path: 'C:/folder'
        ext: 'jpg'

    Returns: 'C:/folder/file003.jpg'
    """
    assert isinstance(ext, str), ('Expected an extension of type str, got: '
                                  f'{ext} of type (type: {type(ext)})')
    latest_file_name = _get_latest_file_name_from_directory(directory_path,
                                                            ext)
    if latest_file_name is None:
        latest_file_name = _get_three_digits_number(1)

    latest_file_path = Path(directory_path, f'{latest_file_name}.{ext}')
    return latest_file_path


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


def increment_file_name(file_name: str, digit_only: bool=True) -> str:
    """Unused - Deprecated?"""
    name_parts = split_digit_sequences(file_name)
    digit_indices = _get_digit_indices(name_parts)
    version = _get_version_from_name_parts_and_digit_sequence(name_parts,
                                                              digit_indices)
    incremented_version = _get_incremented_version(version)
    if digit_only:
        return incremented_version

    name_parts[digit_indices[0]] = incremented_version
    return _rebuild_file_name(name_parts)
# endregion


# region Private Functions
def _get_three_digits_number(input_number):
    return '{:0>3}'.format(input_number)


def _get_incremented_version(version):
    if isinstance(version, str) and not version.isdigit():
        raise ValueError(f'Expected digits version, got: {version} '
                         f'({type(version)}).')
    return _get_three_digits_number(int(version) + 1)


def _get_sorted_digit_versions(sorted_file_names: List[Path]):
    sorted_versions = []
    for file_name in sorted_file_names:
        version = _get_version_from_file_name(file_name)
        sorted_versions.append(version)
    return sorted_versions


def _get_version_from_file_name(file_name: Path) -> int:
    digit_sequences = get_digit_sequences_from_string(f'{file_name}')
    if len(digit_sequences) > 2:
        raise ValueError(f'Expected only one digit sequence in file name, '
                         f'got: {digit_sequences}')
    if not digit_sequences:
        LOGGER.warning(f'No digit sequence could be identified from: '
                       f'{file_name}, returning version 0.')
        return 0
    else:
        return int(digit_sequences[0])


def _get_latest_file_name_from_directory(directory_path: Path,
                                         ext: str) -> Path:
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
    latest_file_name = _get_latest_version(sorted_file_names)
    return latest_file_name


def _get_version_from_name_parts_and_digit_sequence(name_parts, digit_indices):
    digit_sequences = [name_parts[i] for i in digit_indices]
    amount = len(digit_sequences)
    assert amount == 1, ('Expected only one digit sequence in the file name, '
                         f'got {amount}: {digit_sequences}.')
    if not digit_sequences:
        return 0
    else:
        return digit_sequences[0]


def _rebuild_file_name(parts_list: List[Union[str, int]]) -> str:
    """
    Rebuilds a string from a list containing strings and integers.

    Parameters:
    parts_list (list): The list containing strings and integers.

    Returns:
    str: The reconstructed string.

    Example:
    >>> _rebuild_file_name(['apple', 123, 'banana', 45, 'cherry', 6])
    'apple123banana45cherry6'
    """
    return ''.join(str(part) for part in parts_list)


def _get_digit_indices(elements_list: List[Union[str, int]]) -> list:
    """
    Returns the indices of all elements in the list that are digit sequences.

    Parameters:
    elements_list (list): The list containing mixed elements, including strings
    and digit sequences.

    Returns:
    list: A list of indices where the elements are digit sequences.

    Example:
    >>> _get_digit_indices(['apple', '123', 'banana', '456', 'cherry', '789'])
    [1, 3, 5]
    """
    return [i for i, part in enumerate(elements_list) if isinstance(part, int)]


def _get_latest_version(versions: List[Path]) -> Path:
    """
    TODO - Check file date and sort by date?
    Args:
        versions:

    Returns: last index of given list (alphabetical order)
    """
    return versions[-1] if versions else None
# endregion