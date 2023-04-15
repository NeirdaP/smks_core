import os
import glob
from smks_core.logging import LOGGER, SPACE, Indent


def get_versions(directory_path, ext):
    """
    return all .ext files in given directory
    """
    ind = Indent(0)
    LOGGER.debug(f'{ind.nt()}Getting versioned files from directory:')
    LOGGER.debug(f'{ind.nt(1)}{directory_path}')
    versioned_files = glob.glob(f'{directory_path}/*.{ext}')
    LOGGER.debug(f'{ind.nt(2)}versioned_files:')

    versions = []
    for file in versioned_files:
        LOGGER.debug(f'{ind.nt(3)}- {file}')
        basename = os.path.basename(file)
        version, ext = os.path.splitext(basename)
        LOGGER.debug(f'{ind.nt(4)}- {version} (ext: {ext})')
        versions.append(version)
    return sorted(versions)


def get_latest_version(directory_path, ext):
    ind = Indent(0)
    versions = get_versions(directory_path, ext)
    LOGGER.info(f'{ind.nt()}versions:')
    for version in versions:
        LOGGER.info(f'{ind.nt(1)}- {version}')
    return versions[-1] if versions else None


def get_incremented_version(version):
    if isinstance(version, str) and not version.isdigit():
        raise ValueError(f'Expected digits version, got: {version} '
                         f'({type(version)}).')
    return '{:0>3}'.format(int(version) + 1)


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
