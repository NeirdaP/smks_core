import os
from pathlib import Path

AXIS_TO_ROTATION_DICT = {(0, 0, 1) : (90, 0, 0),
                         (1, 0, 0) : (0, 0, -90),
                         (0, 0, -1): (-90, 0, 0),
                         (-1, 0, 0): (0, 0, 90),
                         (0, -1, 0): (180, 0, 0),
                         (0, 0, 0) : (0, 0, 0)}
DEFAULT_ORIENTATION = (0, 0, 0)


current_file_path = os.path.abspath(__file__)
current_file_path_parts = current_file_path.split(os.path.sep)
current_file_dir = os.path.sep.join(current_file_path_parts[:-1])


SHAPES_LIB_JSON_FILE_PATH = Path(current_file_dir, 'data.json')
