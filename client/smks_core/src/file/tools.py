# Standard Libraries
import ast
from pathlib import Path
from typing import Optional, Any, NamedTuple

# Core - Pipe
from smks_core.src.pipe.config import TaskType
from smks_core.src.pipe.directories import get_initialized_directory

# Core - Python
from smks_core.src.python.file_paths.versionning import (
    get_latest_file_path_from_directory)
from smks_core.src.python.object_types import check_type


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


def get_latest_data_file_path(data_type: NamedTuple,
                              asset_data_directory: Path,
                              task_type: TaskType):
    check_type(asset_data_directory, Path, 'asset_data_directory')
    directory = get_initialized_directory(asset_data_directory, task_type,
                                          data_type.name)
    return get_latest_file_path_from_directory(directory, data_type.ext)
