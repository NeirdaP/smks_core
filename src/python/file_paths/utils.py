from typing import List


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
