import os

from smks_core.logging import LOGGER
from smks_core.maya.rigging.shapes_lib import SHAPES_LIB_JSON_FILE_PATH
from smks_core.maya.rigging.shapes_lib.exceptions import (
    ShapeNameAlreadyExistsError)
from smks_core.python.json_tools import get_json_content, write_json_file


def get_shapes_lib_dict(path=SHAPES_LIB_JSON_FILE_PATH):
    try:
        return get_json_content(path)
    except Exception as e:
        LOGGER.error(str(e))
        return {}


def is_available_shape_name(shape_name):
    """Check if a shape definition wit given shape_name already exists"""
    shapes_lib_dict = get_shapes_lib_dict()
    if shape_name in shapes_lib_dict:
        raise ShapeNameAlreadyExistsError(f"A shape named '{shape_name}' has "
                                          f"already been declared. Do you "
                                          f"want to override it?")
    return True


def update_shapes_lib(shape_name, curve_script):

    # Check if file already exists
    if os.path.isfile(SHAPES_LIB_JSON_FILE_PATH):
        file_dict = get_json_content(SHAPES_LIB_JSON_FILE_PATH)

        # Check if shape_name already exists in file_dict
        if is_available_shape_name(shape_name):
            LOGGER.warning(f"A shape named '{shape_name}' has already been "
                           "declared. Overriding it...")

        # Update content with new shape
        file_dict.update({shape_name: curve_script})

        LOGGER.info(f'writing file at {SHAPES_LIB_JSON_FILE_PATH}...')
        write_json_file(file_dict, SHAPES_LIB_JSON_FILE_PATH)
    return True


def get_ordered_shapes_list(default):
    ordered_shapes_list = []
    for item in sorted(get_shapes_lib_dict().keys()):
        if item not in ordered_shapes_list:
            if item == default:
                ordered_shapes_list.insert(0, item)
            else:
                ordered_shapes_list.append(item)

    return ordered_shapes_list


def get_shape_dicts(shape_name):
    if not shape_name:
        raise NameError('shape_name cannot be empty.')
    if not isinstance(shape_name, string_types):
        raise RuntimeError(f'shape_name input should be a of type '
                           f'{string_types}. Given {type(shape_name)}')
    shapes_lib = get_shapes_lib_dict()
    if shape_name not in shapes_lib:
        raise NameError(f"shape_name '{shape_name}' has no shape_dicts "
                        f"definition in shapes_lib")
    shape_dicts = shapes_lib.get(shape_name)
    return shape_dicts


def get_shapes_name():
    return list(get_shapes_lib_dict().keys())
