import os

from smks_core.src.logging.singletons import LOGGER


def prepare_directory(dir_name: str):
    """
    Create given directory, including missing parent directories only if it
    does not already exist
    """
    if not os.path.isdir(dir_name):
        LOGGER.info(f'Creating all missing directories to path: {dir_name}')
        os.makedirs(dir_name)
