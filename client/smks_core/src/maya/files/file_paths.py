import os

from maya import cmds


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


def get_windows_path(maya_file_path):
    """
    :return: file path using exclusively '\\' separators
    :rtype: str
    """
    win_path = maya_file_path.replace('/', '\\')
    return win_path


def get_maya_path(windows_file_path):
    """
    :return: file path using exclusively '/' separators
    :rtype: str
    """
    maya_path = windows_file_path.replace('\\', '/')
    return maya_path


def get_scene_full_path() -> str:
    return cmds.file(query=True, sceneName=True)
