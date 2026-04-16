from __future__ import annotations

# Standard Libraries
import tempfile
from pathlib import Path


def _get_smks_core_logs_directory(logger_name='smks_core') -> Path:
    """'C:\\Users\\<USER_NAME>\\AppData\\Local\\Temp\\smks_core_logs'"""
    # user_temp_directory = get_user_temp_directory()
    user_temp_directory = Path(tempfile.gettempdir())

    directory_path = user_temp_directory.joinpath(f'{logger_name}_logs')
    _prepare_directory(directory_path)
    return directory_path.joinpath(f'{logger_name}_log.txt')


def _prepare_directory(dir_name: str | Path):
    """
    Ensure the given directory exists. Creates all missing parent directories
    if necessary.
    """
    path = Path(dir_name)
    if path.is_file():
        raise ValueError(f'Expected a directory, got: {path}.')
    if not path.is_dir():
        print(f'Creating all missing directories to path: {path}.')
        path.mkdir(parents=True, exist_ok=True)
    return path
