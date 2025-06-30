import os
import tempfile
from glob import glob
from pathlib import Path
from typing import List

from smks_core.src.file.exceptions import FileExtensionError


def get_user_directory():
    """C:\\Users\\simon.reynaud\\Documents"""
    # return os.path.normpath(os.path.expanduser("~"))
    return Path("~").expanduser().resolve(strict=False)


def get_user_temp_directory() -> Path:
    """C:\\Users\\SIMON~1.REY\\AppData\\Local\\Temp"""
    return Path(tempfile.gettempdir())


def get_extension_from_file_path(file_path):
    file_name, file_extension = os.path.splitext(file_path)
    _ext = file_extension.lower()
    if not _ext.startswith('.'):
        raise FileExtensionError(f'Expected an extension starting with ., got:'
                                 f' {_ext}')
    return _ext[1:]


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


def get_file_name_from_file_path(file_path: str) -> str:
    """
    Args:
        file_path: 'C:/folder/file001.jpg'

    Returns:
        'file001'
    """
    base_name = os.path.basename(file_path)
    return os.path.splitext(base_name)[0]


def get_files_from_directory(directory_path: Path, ext: str) -> List[Path]:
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
    return list(map(Path, glob(f'{directory_path}/*{ext}')))


def get_sorted_file_names(file_names: List[Path]) -> List[Path]:
    """
    Strip given file paths from directory_path and extension and return them
    all sorted.
    """
    file_names = [os.path.splitext(_)[0] for _ in file_names]
    return list(map(Path, sorted(file_names)))
