import ast
import os
import tempfile
from glob import glob
from pathlib import Path
from typing import Union, List, Optional, Any

from smks_core.src.files.exceptions import (DirectoryPathError,
                                            FileExtensionError)


def _void_progress_visitor(progress, message):
    pass


def _void_logger(message):
    pass


def check_file(file_path):
    """Return True if given file_apth exists of False otherwise."""
    return os.path.isfile(file_path)


def check_file_exists(file_path):
    """Check if file exists."""
    return os.path.isfile(file_path)


def check_directory_exists(directory_path):
    return os.path.isdir(directory_path)


def prepare_directory(dir_name: Union[str, Path]):
    """
    Ensure the given directory exists. Creates all missing parent directories
    if necessary.
    """
    path = Path(dir_name)
    if path.is_file():
        raise DirectoryPathError(f'Expected a directory, got: {path}.')
    if not path.is_dir():
        print(f'Creating all missing directories to path: {path}.')
        path.mkdir(parents=True, exist_ok=True)
    return path


def init_directory(directory_path: Path) -> Path:
    """
    Initialize and validate a directory path.
    Raises DirectoryPathError if the path looks like a file.
    """
    if directory_path is None:
        raise RuntimeError('No path selected.')

    path = Path(directory_path)
    if '.' in path.name:
        raise DirectoryPathError(f'Expected a directory with no \'.\', got: '
                                 f'{path}')
    return prepare_directory(directory_path)


def split_path(file_path: str, separators: List[str]=None):
    """
    split_path.

    Return a list of split path parts whatever separator has been provided.
    """
    if separators is None:
        separators = ['\\', '/']

    split_parts = []
    for separator in separators:
        path_parts = file_path.split(separator)
        if len(path_parts) > len(split_parts):
            split_parts = list(path_parts)
    return split_parts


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


def get_constant_from_file_ast(file_path, constant_name: str) -> Optional[Any]:
    """
    Extracts the value of a constant from a Python file using the Abstract
    Syntax Tree (AST).

    Args:
        file_path (str or Path): Path to the Python file from which the
        constant will be extracted.
        constant_name (str): The name of the constant to look for (e.g.,
        'MY_CONSTANT').

    Returns:
        The value assigned to the constant if found, otherwise None.
        Only handles simple constant values like literals (strings, numbers,
        lists, dicts).
    """
    with open(file_path, 'r') as file:
        tree = ast.parse(file.read(), filename=file_path)

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == constant_name:
                    return ast.literal_eval(node.value)
    return None
