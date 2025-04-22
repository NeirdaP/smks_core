import os
import tempfile
from pathlib import Path

from smks_core.src.logging import LOGGER


def get_user_directory():
    """C:\\Users\\simon.reynaud\\Documents"""
    # return os.path.normpath(os.path.expanduser("~"))
    return Path("~").expanduser().resolve(strict=False)


def get_user_temp_directory():
    """C:\\Users\\SIMON~1.REY\\AppData\\Local\\Temp"""
    return tempfile.gettempdir()


def normpath(func):
    """
    Decorator that normalizes str paths.
    Args:
        func:

    Returns:

    """
    def wrapper(*args, **kwargs):
        path = func(*args, **kwargs)
        normalized_path = os.path.normpath(path)
        return normalized_path
    return wrapper


def prepare_directory(dirname):
    """
    Create given directory, including missing parent directories only if it
    does not already exist
    """
    if not os.path.isdir(dirname):
        LOGGER.info(f'Creating all missing directories to path: {dirname}')
        os.makedirs(dirname)


def check_file(file_path):
    """Return True if given file_apth exists of False otherwise."""
    return os.path.isfile(file_path)


def check_file_exists(file_path):
    """Check if file exists."""
    return os.path.isfile(file_path)
