import os
from pathlib import Path
from typing import List, Dict, Any

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.presets.constants import (
    SHAPES_LIB_JSON_FILE_PATH)
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.dag.shapes.presets.exceptions import (
    ShapeNameAlreadyExistsError)
from smks_core.src.python.dicts import print_dict
from smks_core.src.python.json_tools import get_json_content, write_json_file

from smks_core.src.python.object_types import check_type


class ShapePresetFacade:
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
                    f"A shape named '{shape_name}' has already been declared. "
                    f"Do you want to override it?")
        return True

    def add_shape_definition(self, shape_name,
                             curve_script: List[Dict[str, Any]],
                             override=False):
        file_dict = self.shape_definitions

        # Check if shape_name already exists in file_dict
        if override or self.is_available_shape_name(shape_name):
            if override:
                LOGGER.warning(f"A shape named '{shape_name}' has already "
                               f"been declared. Overriding it...")

        # Update content with new shape
        file_dict.update({shape_name: curve_script})

        LOGGER.info(f'writing file at {self.path}...')
        print_dict(file_dict, 'file_dict')
        write_json_file(file_dict, self.path)
        return True

    def store_curve_script(self, name, curve_scripts: List[Dict[str, Any]],
                           override=False):
        if override or self.is_available_shape_name(name):
            self.add_shape_definition(name, curve_scripts, override=override)
            return (f'A New curve scripts named {name} has been added to the '
                    f'Shape Presets data.')

    def get_ordered_shapes_list(self, default) -> List:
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


SHAPE_PRESETS = ShapePresetFacade().get_ordered_shapes_list(ShapePreset.CIRCLE)
