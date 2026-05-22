from pathlib import Path

from smks_core.src.maya.core.nodes.dag.shapes._deprecated_presets.constants import (
    SHAPES_LIB_JSON_FILE_PATH)
from smks_core.src.smks_utils.files import get_json_content, write_json_file


def split_data_file():
    shape_data_dict = get_json_content(SHAPES_LIB_JSON_FILE_PATH)
    for shape_name, shape_definition in shape_data_dict.items():
        shape_file = Path(SHAPES_FOLDER, f'{shape_name.lower()}.json')
        write_json_file(shape_definition, shape_file)
        print(f"[+] Generated json file with {len(shape_name)} shapes at: "
              f"{shape_file}")
