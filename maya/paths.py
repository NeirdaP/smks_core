import os


def get_normalized_maya_path(file_path) -> str:
    """
    First normalizes given file path and then converts it to a maya_path (
    using / separators instead of \)
    Args:
        file_path:

    Returns: Normalized maya path
    """
    normalized_file_path = os.path.normpath(file_path)
    maya_file_path = normalized_file_path.replace('\\', MAYA_PATH_SEPARATOR)
    return maya_file_path


MAYA_PATH_SEPARATOR = '/'
