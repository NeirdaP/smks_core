import os
from glob import glob


def get_three_digits_number(input_number):
    return '{:0>3}'.format(input_number)

DEFAULT_VERSION = get_three_digits_number(1)


def get_versions(directory_path, ext):
    """
    return all .ext files in given directory
    """
    versioned_files = glob(f'{directory_path}/*.{ext}')

    versions = []
    for file in versioned_files:
        basename = os.path.basename(file)
        version, ext = os.path.splitext(basename)
        versions.append(version)
    return sorted(versions)


def get_latest_version(directory_path, ext):
    versions = get_versions(directory_path, ext)
    return versions[-1] if versions else None


def get_incremented_version(version):
    if isinstance(version, str) and not version.isdigit():
        raise ValueError(f'Expected digits version, got: {version} '
                         f'({type(version)}).')
    return get_three_digits_number(int(version) + 1)


def increment_path(file_path):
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

def get_incremented_file_path(directory, data_type, ext):
    """

    Args:
        directory (str): directory path.
        data_type (str): prefix of the file base_name ('asset_structure',
        'guides_matrix', 'anim_shapes', etc...)
        ext (str): extension without dot ('json').

    Returns:

    """
    versions = get_versions(directory, ext)
    version = get_three_digits_number(len(versions) + 1)
    base_name = f'{data_type}_{version}.{ext}'
    incremented_file_path = os.path.join(directory, base_name)
    return incremented_file_path

