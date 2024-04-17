import os


def get_maya_path(file_path):
    normalized_file_path = os.path.normpath(file_path)
    maya_file_path = normalized_file_path.replace('\\', MAYA_PATH_SEPARATOR)
    return maya_file_path


MAYA_PATH_SEPARATOR = '/'
