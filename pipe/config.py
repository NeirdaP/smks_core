from collections import namedtuple
from enum import Enum

CLEAN_SUFFIX = 'clean_backup'
CLEAN_BACKUP_GRP = '_'.join([CLEAN_SUFFIX, 'grp'])
MSH_GRP = 'msh_grp'
VRAY_ATTR = 'vrayUserAttributes'  # OBSOLETE
RESULTS_SET_NAME = 'results_set'
RESULT_PART = 'RESULT'
HIDE_SET_NAME = 'hide_set'
HEAD_CHILDREN_SET_NAME = 'head_children_set'
project_settings = {'minus': {'NS': ('CHARS', 'PROPS', 'CAM'), }, }
ASSET_TYPES = ('CHARS', 'PROPS', 'CAMS', 'SETS')
FACIAL_NS = 'facial'
MINUS_NS = project_settings.get('minus').get('NS')


class TaskType:
    MOD = 'Mod'
    RIG = 'Rig'
    FACIAL = 'Facial'


class DataType:
    SKIN = 'skin'
    MODEL = 'model'
    SHAPES = 'shapes'
    FACIAL = 'facial'
    GUIDES = 'guides'
    ASSET_STRUCTURE = 'asset_structure'


class FilExtension:
    XML = 'xml'
    JSON = 'json'
    MA = 'ma'
    MAYA_ASCII = 'ma'
    OBJ = 'obj'
    DKANIM = 'dkAnim'


class DataTypesExtension:
    SKIN = FilExtension.JSON
    SHAPES = FilExtension.JSON
    GUIDES = FilExtension.JSON
    ASSET_STRUCTURE = FilExtension.JSON


# class PymonkDataType(object):
#     def __init__(self, name, ext):
#         self._name = name
#         self._ext = ext
#
#     @property
#     def name(self):
#         return self._name
#
#     @property
#     def ext(self):
#         return self._ext

PymonkDataType = namedtuple('PymonkDataType', ['name', 'ext'])
SKIN_DATA_TYPE = PymonkDataType(name=DataType.SKIN,
                                ext=DataTypesExtension.SKIN)
SHAPES_DATA_TYPE = PymonkDataType(name=DataType.SHAPES,
                                  ext=DataTypesExtension.SHAPES)
GUIDES_DATA_TYPE = PymonkDataType(name=DataType.GUIDES,
                                  ext=DataTypesExtension.GUIDES)
ASSET_STRUCTURE_DATA_TYPE = PymonkDataType(
        name=DataType.ASSET_STRUCTURE, ext=DataTypesExtension.ASSET_STRUCTURE)


class SkinAction:
    IMPORT = 'import'
    EXPORT = 'export'
    RESTORE = 'restore'

VALID_ACTIONS = (SkinAction.IMPORT, SkinAction.EXPORT, SkinAction.RESTORE)


def get_data_type_from_name(name):
    data_types_dict = {
        DataType.SKIN                 : SKIN_DATA_TYPE,
        DataType.SHAPES               : SHAPES_DATA_TYPE,
        DataType.GUIDES               : GUIDES_DATA_TYPE,
        DataType.ASSET_STRUCTURE      : ASSET_STRUCTURE_DATA_TYPE}
    return data_types_dict.get(name)
