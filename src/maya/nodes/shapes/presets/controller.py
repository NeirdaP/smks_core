import os
from pathlib import Path

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.shapes.presets.constants import (
    SHAPES_LIB_JSON_FILE_PATH)
from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.shapes.presets.exceptions import (
    ShapeNameAlreadyExistsError)
from smks_core.src.python.json_tools import get_json_content, write_json_file

from smks_core.src.python.object_types import check_type


class ShapePresetController(object):
    def __init__(self):
        self._path = SHAPES_LIB_JSON_FILE_PATH
        if not os.path.isfile(self.path):
            raise RuntimeError(f'File {self.path} does not exist.')

    @property
    def path(self) -> Path:
        return self._path

    @property
    def shape_definitions(self) -> dict:
        try:
            return get_json_content(self.path)
        except Exception as e:
            LOGGER.error(str(e))
            return {}

    @property
    def shape_names(self) -> list:
        return list(self.shape_definitions.keys())

    def is_available_shape_name(self, shape_name) -> bool:
        if shape_name in self.shape_names:
            raise ShapeNameAlreadyExistsError(
                f"A shape named '{shape_name}' has "
                f"already been declared. Do you "
                f"want to override it?")
        return True

    def add_shape_definition(self, shape_name, curve_script, override=False):

        file_dict = self.shape_definitions

        # Check if shape_name already exists in file_dict
        if override or self.is_available_shape_name(shape_name):
            if override:
                LOGGER.warning(f"A shape named '{shape_name}' has already "
                               f"been declared. Overriding it...")

        # Update content with new shape
        file_dict.update({shape_name: curve_script})

        LOGGER.info(f'writing file at {self.path}...')
        write_json_file(file_dict, self.path)
        return True

    def store_curve_script(self, name, curve_scripts, override=False):
        if override or self.is_available_shape_name(name):
            self.add_shape_definition(name, curve_scripts, override=override)
            return (f'A New curve scripts named {name} has been added to the '
                    f'Shape Presets data.')

    def get_ordered_shapes_list(self, default):
        ordered_shapes_list = []
        for item in sorted(self.shape_names):
            if item not in ordered_shapes_list:
                if item == default:
                    ordered_shapes_list.insert(0, item)
                else:
                    ordered_shapes_list.append(item)

        return ordered_shapes_list

    def get_shape_dicts(self, shape_preset: ShapePreset) -> list:
        check_type(shape_preset, ShapePreset, 'shape_preset')
        return self.shape_definitions[shape_preset.value]

# def get_all_shapes_definition_data_from_json(
#         path: str=SHAPES_LIB_JSON_FILE_PATH) -> dict:
#     try:
#         return get_json_content(path)
#     except Exception as e:
#         LOGGER.error(str(e))
#         return {}


# def get_all_shapes_names_from_json():
#     return list(get_all_shapes_definition_data_from_json().keys())


# def is_available_shape_name(shape_name):
#     """Check if a shape definition wit given shape_name already exists"""
#     if shape_name in get_all_shapes_names_from_json():
#         raise ShapeNameAlreadyExistsError(f"A shape named '{shape_name}' has "
#                                           f"already been declared. Do you "
#                                           f"want to override it?")
#     return True


# def get_ordered_shapes_list(default):
#     ordered_shapes_list = []
#     for item in sorted(get_all_shapes_definition_data_from_json().keys()):
#         if item not in ordered_shapes_list:
#             if item == default:
#                 ordered_shapes_list.insert(0, item)
#             else:
#                 ordered_shapes_list.append(item)
#
#     return ordered_shapes_list


def get_shape_dicts(shape_name: str):
    if not shape_name:
        raise NameError(f'Expected a shape name, got: {shape_name}.')
    if not isinstance(shape_name, str):
        raise RuntimeError(f'shape_name input should be a of type {str}. '
                           f'Given {type(shape_name)}')
    shapes_lib_dict = get_all_shapes_definition_data_from_json()
    if shape_name not in shapes_lib_dict:
        raise NameError(f"shape_name '{shape_name}' has no shape_dicts "
                        f"definition in shapes_lib")
    shape_dicts = shapes_lib_dict.get(shape_name)
    return shape_dicts


# def get_shapes_name():
#     return list(get_all_shapes_names_from_json())


# def get(data):
#     lib_dict = LIB_INSTANCE.__dict__
#     lib_data = lib_dict.get(data)
#     return copy.deepcopy(lib_data)
