import os
import copy
from six import string_types
from smks_core.logging import LOGGER
from smks_core.utils.python import json_tools


current_file_path = os.path.abspath(__file__)
LOGGER.debug(f'current_file_path: {current_file_path}')

current_file_path_parts = current_file_path.split(os.path.sep)
LOGGER.debug(f'current_file_path_parts: {current_file_path_parts}')

current_file_dir = os.path.sep.join(current_file_path_parts[:-1])
LOGGER.debug(f'current_file_dir: {current_file_dir}')

SHAPES_LIB_JSON_FILE_PATH = os.path.join(current_file_dir, 'shapes_lib.json')
LOGGER.debug(f'SHAPES_LIB_JSON_FILE_PATH: {SHAPES_LIB_JSON_FILE_PATH}')

DEFAULT_SHAPE_PRESET = 'Circle'


class Lib(object):
    def __init__(self, *args, **kwargs):
        super(Lib, self).__init__(*args, **kwargs)
        self.ROTATION_DICT = {(0, 0, 1): (90, 0, 0),
                              (1, 0, 0): (0, 0, -90),
                              (0, 0, -1): (-90, 0, 0),
                              (-1, 0, 0): (0, 0, 90),
                              (0, -1, 0): (180, 0, 0),
                              (0, 0, 0): (0, 0, 0)}


LIB_INSTANCE = Lib()


def get(data):
    lib_dict = LIB_INSTANCE.__dict__
    LOGGER.debug(f'lib_dict: {lib_dict}')
    lib_data = lib_dict.get(data)
    LOGGER.debug(f'lib_data: {lib_data}')
    return copy.deepcopy(lib_data)


def clashing_shape_definition(shape_name):
    LOGGER.debug('Updating shapes lib...')

    # Check if file already exists
    file_dict = {}
    if os.path.isfile(SHAPES_LIB_JSON_FILE_PATH):
        LOGGER.debug(f'A file already exists at: {SHAPES_LIB_JSON_FILE_PATH}.')

        # If yes get it's content
        LOGGER.debug('Getting file content...')

        file_dict = json_tools.get_dict_from_file(SHAPES_LIB_JSON_FILE_PATH)
        LOGGER.debug(f'file_dict: {file_dict}')

        # Check if shape_name already exists in file_dict
        _shape_definition = file_dict.get(shape_name, {})

        if _shape_definition:
            LOGGER.warning(f"A shape named '{shape_name}' has already been "
                           f"declared. Do you want to override it?")
            return True
        return False
    return False


def update_shapes_lib(shape_name, curve_script):
    LOGGER.debug(f'curve_script: {curve_script}')

    shapes_dicts = []
    for item_name, shapes_dicts in curve_script.items():
        LOGGER.debug(f'shapes_dicts: {shapes_dicts}')

    LOGGER.debug(f'shapes_dicts: {shapes_dicts}')

    LOGGER.info('Updating shapes lib...')

    # Check if file already exists
    file_dict = {}
    if os.path.isfile(SHAPES_LIB_JSON_FILE_PATH):
        LOGGER.debug(f'A file already exists at: {SHAPES_LIB_JSON_FILE_PATH}.')

        # If yes get it's content
        LOGGER.debug('Getting file content...')

        file_dict = json_tools.get_dict_from_file(SHAPES_LIB_JSON_FILE_PATH)
        LOGGER.debug(f'file_dict: {file_dict}')

        # Check if shape_name already exists in file_dict
        clashing_shape_definition = file_dict.get(shape_name, {})

        if clashing_shape_definition:
            LOGGER.warning("A shape named '{shape_name}' has already been "
                           "declared. Overriding it...")

        # Update content with new shape
        LOGGER.debug(f'Updating file_dict with shapes_dicts {shapes_dicts}...')
        file_dict.update({shape_name: shapes_dicts})

        LOGGER.info(f'writing file at {SHAPES_LIB_JSON_FILE_PATH}...')
        json_tools.write_file(file_dict, SHAPES_LIB_JSON_FILE_PATH)
    return True


def get_shapes_lib():
    # Check if file already exists
    if not os.path.isfile(SHAPES_LIB_JSON_FILE_PATH):
        LOGGER.debug(f'No shapes_lib file could be found at: '
                     f'{SHAPES_LIB_JSON_FILE_PATH}.')
        return {}

    # If yes get it's content
    LOGGER.debug('Getting file content...')

    LOGGER.debug(f'json_tools: {json_tools}')
    file_dict = json_tools.get_dict_from_file(SHAPES_LIB_JSON_FILE_PATH)
    LOGGER.debug(f'file_dict: {file_dict}')

    return file_dict


def get_ordered_shapes_list(default):
    ordered_shapes_list = []
    for item in sorted(get_shapes_lib().keys()):
        if item not in ordered_shapes_list:
            if item == default:
                ordered_shapes_list.insert(0, item)
            else:
                ordered_shapes_list.append(item)
    LOGGER.debug(ordered_shapes_list)

    return ordered_shapes_list


def get_shape_dicts(shape_name):
    if not shape_name:
        raise NameError('shape_name cannot be empty.')
    if not isinstance(shape_name, string_types):
        LOGGER.debug(f'shape_name: {shape_name}')
        raise RuntimeError(f'shape_name input should be a of type '
                           f'{string_types}. Given {type(shape_name)}')
    shapes_lib = get_shapes_lib()
    if shape_name not in shapes_lib:
        raise NameError(f"shape_name '{shape_name}' has no shape_dicts "
                        f"definition in shapes_lib")
    shape_dicts = shapes_lib.get(shape_name)
    return shape_dicts


def get_shapes_name():
    return list(get_shapes_lib().keys())


class ShapePresets:
    ARROW = 'Arrow'
    ARROW2 = 'Arrow2'
    ARROW4 = 'Arrow4'
    BROW = 'Brow'
    CIRCLE = 'Circle'
    CUBE = 'Cube'
    EYES = 'Eyes'
    FINGERS = 'Fingers'
    FLY = 'Fly'
    FOCUS = 'Focus'
    HALFMOON = 'HalfMoon'
    HEART = 'Heart'
    LOCATORTHICK = 'LocatorThick'
    PAN = 'Pan'
    PIN = 'Pin'
    PIN4 = 'Pin4'
    POOP = 'Poop'
    ROUNDARROW = 'RoundArrow'
    SENZUBEAN = 'SenzuBean'
    SHIFTEDSQUARE = 'ShiftedSquare'
    SHIFTEDCIRCLE = 'ShiftedCircle'
    SHIFTEDCUBE = 'ShiftedCube'
    SPHERE = 'Sphere'
    SQUARE = 'Square'
    TILT = 'Tilt'
    AXES_CTR = 'axes_ctr'

