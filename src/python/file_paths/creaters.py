import os
from pathlib import Path
from typing import Union


def prepare_directory(dir_name: Union[str, Path]):
    """
    Create given directory, including missing parent directories only if it
    does not already exist
    """
    if isinstance(dir_name, Path):
        dir_name = str(dir_name)
    if not os.path.isdir(dir_name):
        print(f'Creating all missing directories to path: {dir_name}')
        os.makedirs(dir_name)
