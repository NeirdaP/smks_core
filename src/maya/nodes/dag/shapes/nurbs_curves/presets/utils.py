# Standard Libraries
from pathlib import Path
from typing import List, Dict, Any

# Core - Logging
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset

# Core - Python
from smks_core.src.python.file_paths.getters import get_files_from_directory
from smks_core.src.python.json_tools import get_json_content, write_json_file
from smks_core.src.python.object_types import check_type
from smks_core.src.python.strings import snake_to_upper_name

# Core - Maya - Nodes
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.constants import(
    SHAPE_PRESETS_DIRECTORY, ENUM_OUTPUT)

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.exceptions import (
    ShapeNameAlreadyExistsError, NoShapeDefinitionError)


# region Public Functions
def get_shape_names():
    """Return a list of shape names (without extensions) from a folder."""
    return [_.stem for _ in _get_shape_files()]


def get_shape_dicts(shape_preset: ShapePreset) -> list:
    check_type(shape_preset, ShapePreset, 'shape_preset')
    # return _get_shape_definitions()[shape_preset.value]  # deprecated
    for file in _get_shape_files():
        LOGGER.info(f'shape_preset.value: {shape_preset.value}')
        LOGGER.info(f'file.stem: {file.stem}')
        if shape_preset.value == file.stem:
            LOGGER.info(f'Getting shape definition from file: {file}')
            return get_json_content(file)
    raise NoShapeDefinitionError('Unable to get a shape definition from: '
                                 f'{shape_preset}')


def store_curve_script(name: str,
                       curve_scripts: List[Dict[str, Any]],
                       override=False):
    if override or _is_available_shape_name(name):
        _add_shape_definition(name, curve_scripts, override=override)
        _generate_enum_from_shape_presets()
        return (f'A New curve scripts named {name} has been added to the '
                f'Shape Presets data.')


def get_ordered_shapes_list(default) -> List:
    ordered_shapes_list = []
    for item in sorted(get_shape_names()):
        if item not in ordered_shapes_list:
            if item == default:
                ordered_shapes_list.insert(0, item)
            else:
                ordered_shapes_list.append(item)
    return ordered_shapes_list
# endregion


# region Private Functions
def _get_shape_files(directory_path: Path=SHAPE_PRESETS_DIRECTORY):
    return get_files_from_directory(directory_path, ext='json')

def _generate_enum_from_shape_presets():
    shape_names = get_shape_names()
    enum_code = _generate_enum_code(shape_names)
    with open(ENUM_OUTPUT, "w") as f:
        f.write(enum_code)
    print(f"✅ Generated Enum with {len(shape_names)} shapes in {ENUM_OUTPUT}")


def _generate_enum_code(shape_names):
    """Generate the Python code for the Enum."""
    lines = [
        "from enum import Enum",
        "",
        "class ShapePreset(Enum):"
    ]
    if not shape_names:
        lines.append("    pass  # No shapes found")
    else:
        for shape in shape_names:
            enum_name = snake_to_upper_name(shape)
            lines.append(f"    {enum_name} = \"{shape}\"")
    return "\n".join(lines)


def _get_shape_definitions() -> dict:
    try:
        return get_json_content(SHAPE_PRESETS_DIRECTORY)
    except Exception as e:
        LOGGER.error(str(e))
        return {}


def _add_shape_definition(shape_name: str,
                          curve_script: List[Dict[str, Any]],
                          override=False):
    shape_file = Path(SHAPE_PRESETS_DIRECTORY, f'{shape_name.lower()}.json')
    write_json_file(curve_script, shape_file)
    print(f"✅ Generated json file with {len(shape_name)} shapes at: "
          f"{shape_file}")

def _is_available_shape_name(shape_name) -> bool:
    if shape_name in get_shape_names():
        raise ShapeNameAlreadyExistsError(
                f"A shape named '{shape_name}' has already been declared. "
                f"Do you want to override it?")
    return True
# endregion
SHAPE_PRESETS = get_ordered_shapes_list(ShapePreset.CIRCLE)
