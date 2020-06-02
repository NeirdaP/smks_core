import os
import copy
import logging
from smks_core.utils.python import json_tools


logger = logging.getLogger(':')
logger.setLevel(logging.INFO)

current_file_path = os.path.abspath(__file__)
logger.debug('current_file_path: {}'.format(current_file_path))

current_file_path_parts = current_file_path.split(os.path.sep)
logger.debug('current_file_path_parts: {}'.format(current_file_path_parts))

current_file_dir = os.path.sep.join(current_file_path_parts[:-1])
logger.debug('current_file_dir: {}'.format(current_file_dir))

SHAPES_LIB_JSON_FILE_PATH = os.path.join(
    current_file_dir, 'bank', 'shapes_lib.json')
logger.debug('SHAPES_LIB_JSON_FILE_PATH: {}'.format(SHAPES_LIB_JSON_FILE_PATH))

DEFAULT_SHAPE_PRESET = 'Circle'


class Lib(object):
    def __init__(self, *args, **kwargs):
        super(Lib, self).__init__(*args, **kwargs)
        self.ROTATION_DICT = {
            (0, 0, 1): (90, 0, 0),
            (1, 0, 0): (0, 0, -90),
            (0, 0, -1): (-90, 0, 0),
            (-1, 0, 0): (0, 0, 90),
            (0, -1, 0): (180, 0, 0),
            (0, 0, 0): (0, 0, 0),
        }


instance = Lib()


def get(data):
    lib_dict = instance.__dict__
    logging.debug('lib_dict: {}'.format(lib_dict))
    lib_data = lib_dict.get(data)
    logging.debug('lib_data: {}'.format(lib_data))
    return copy.deepcopy(lib_data)


def clashing_shape_definition(shape_name):
    logger = logging.getLogger('update_shapes_lib')
    logger.setLevel(logging.INFO)

    logger.info('Updating shapes lib...')

    # Check if file already exists
    file_dict = {}
    if os.path.isfile(SHAPES_LIB_JSON_FILE_PATH):
        logger.debug(
            'A file already exists at: {}.'.format(SHAPES_LIB_JSON_FILE_PATH))

        # If yes get it's content
        logger.debug('Getting file content...')

        file_dict = json_tools.get_dict_from_file(SHAPES_LIB_JSON_FILE_PATH)
        logger.debug('file_dict: {}'.format(file_dict))

        # Check if shape_name already exists in file_dict
        clashing_shape_definition = file_dict.get(shape_name, {})

        if clashing_shape_definition:
            logger.warning(
                "A shape nammed '{}' has already been declared. Do you want to"
                " override it?".format(shape_name))
            return True
        return False
    return False


def update_shapes_lib(shape_name, curve_script):
    logger = logging.getLogger('update_shapes_lib')
    logger.setLevel(logging.DEBUG)

    logger.debug('curve_script: {}'.format(curve_script))

    shapes_dicts = []
    for item_name, shapes_dicts in curve_script.iteritems():
        logger.debug('shapes_dicts: {}'.format(shapes_dicts))

    logger.debug('shapes_dicts: {}'.format(shapes_dicts))

    logger.info('Updating shapes lib...')

    # Check if file already exists
    file_dict = {}
    if os.path.isfile(SHAPES_LIB_JSON_FILE_PATH):
        logger.debug(
            'A file already exists at: {}.'.format(SHAPES_LIB_JSON_FILE_PATH))

        # If yes get it's content
        logger.debug('Getting file content...')

        file_dict = json_tools.get_dict_from_file(SHAPES_LIB_JSON_FILE_PATH)
        logger.debug('file_dict: {}'.format(file_dict))

        # Check if shape_name already exists in file_dict
        clashing_shape_definition = file_dict.get(shape_name, {})

        if clashing_shape_definition:
            logger.warning(
                "A shape nammed '{}' has already been declared. "
                "Overriding it...".format(shape_name))

        # Update content with new shape
        logger.debug(
            'Updating file_dict with shapes_dicts {}...'
            .format(shapes_dicts))
        file_dict.update({shape_name: shapes_dicts})

        logger.info(
            'writing file at {}...'.format(SHAPES_LIB_JSON_FILE_PATH))
        json_tools.write_file(file_dict, SHAPES_LIB_JSON_FILE_PATH)
    return True


def get_shapes_lib():
    logger = logging.getLogger('get_shapes_from_lib')
    logger.setLevel(logging.INFO)

    # Check if file already exists
    if not os.path.isfile(SHAPES_LIB_JSON_FILE_PATH):
        logger.debug(
            'No shapes_lib file could be found at: {}.'
            .format(SHAPES_LIB_JSON_FILE_PATH))
        return {}

    # If yes get it's content
    logger.debug('Getting file content...')

    logging.info('json_tools: {}'.format(json_tools))
    file_dict = json_tools.get_dict_from_file(SHAPES_LIB_JSON_FILE_PATH)
    logger.debug('file_dict: {}'.format(file_dict))

    return file_dict


def get_ordered_shapes_list(default):
    ordered_shapes_list = []
    for item in sorted(get_shapes_lib().keys()):
        if item not in ordered_shapes_list:
            if item == default:
                ordered_shapes_list.insert(0, item)
            else:
                ordered_shapes_list.append(item)
    logging.debug(ordered_shapes_list)

    return ordered_shapes_list


def get_shape_dicts(shape_name):
    if not shape_name:
        raise NameError('shape_name cannot be empty.')
    input_type = type(shape_name)
    valid_types = (str, unicode)
    if input_type not in valid_types:
        logger.debug('shape_name: {}'.format(shape_name))
        raise RuntimeError(
            'shape_name input should be a of type {}. Given {}'.format(
                valid_types, input_type))
    shapes_lib = get_shapes_lib()
    if shape_name not in shapes_lib:
        raise NameError(
            "shape_name '{}' has no shape_dicts definition in shapes_lib"
            .format(shape_name))
    shape_dicts = shapes_lib.get(shape_name)
    return shape_dicts


def get_shapes_name():
    return get_shapes_lib.keys()
