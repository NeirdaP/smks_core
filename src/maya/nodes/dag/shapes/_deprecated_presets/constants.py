import os
from pathlib import Path


current_file_path = os.path.abspath(__file__)
current_file_path_parts = current_file_path.split(os.path.sep)
current_file_dir = os.path.sep.join(current_file_path_parts[:-1])
SHAPES_LIB_JSON_FILE_PATH = Path(current_file_dir, '/data.json')
