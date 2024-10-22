import ast
from typing import Optional, Any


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
