import os
import glob
import logging


SPACE = ' ' * 4


def get_versions(directory_path, ext):
    """
    return all .ext files in given directory
    """
    logging.info('Getting versionned files from directory:')
    logging.info('{}{}'.format(SPACE, directory_path))
    versioned_files = glob.glob('{}/*.{}'.format(directory_path, ext))
    logging.info('{}versioned_files:'.format(SPACE * 2))

    versions = []
    for file in versioned_files:
        logging.info('{}- {}'.format(SPACE * 3, file))
        basename = os.path.basename(file)
        version, ext = os.path.splitext(basename)
        logging.info('{}- {} (ext: {})'.format(SPACE * 4, version, ext))
        versions.append(version)
    return sorted(versions)


def get_latest_version(directory_path, ext):
    versions = get_versions(directory_path, ext)
    logging.info('versions:')
    for version in versions:
        logging.info('{}- {}'.format(SPACE * 1, version))
    return versions[-1] if versions else None


def get_incremented_version(version):
    if isinstance(version, basestring) and not version.isdigit():
        raise ValueError('Expected digits version, got: {} ({}).'.format(
            version, type(version)))
    return '{:0>3}'.format(int(version) + 1)


def increment_path(file_path):
    """
    :param file_path: Input file path
    (should containt a digit versioning in the tail)
    :return: file_path where digit version has been incremented
    :rtype: str
    """
    head, tail = os.path.split(file_path)
    # Get version from tail
    version, ext = os.path.splitext(tail)
    # Increment tail
    incremented_tail = '{}{}'.format(get_incremented_version(version), ext)
    # return incremented path
    return os.path.join(head, incremented_tail)
