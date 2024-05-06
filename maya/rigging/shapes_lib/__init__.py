import os
import copy

from smks_core.maya.rigging.shapes_lib.config import LIB_INSTANCE

current_file_path = os.path.abspath(__file__)
current_file_path_parts = current_file_path.split(os.path.sep)
current_file_dir = os.path.sep.join(current_file_path_parts[:-1])

SHAPES_LIB_JSON_FILE_PATH = os.path.join(current_file_dir, 'shapes_lib.json')


def get(data):
    lib_dict = LIB_INSTANCE.__dict__
    lib_data = lib_dict.get(data)
    return copy.deepcopy(lib_data)
