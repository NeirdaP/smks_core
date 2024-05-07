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


class TaskType(Enum):
    MOD = 'Mod'
    RIG = 'Rig'
    FACIAL = 'Facial'


class DataType(Enum):
    SKIN = 'skin'
    MODEL = 'model'
    SHAPES = 'shapes'
    FACIAL = 'facial'
    GUIDES = 'guides'
    ASSET_STRUCTURE = 'asset_structure'


class FilExtension(Enum):
    XML = 'xml'
    JSON = 'json'
    MA = 'ma'
    MAYA_ASCII = 'ma'
    OBJ = 'obj'
    DKANIM = 'dkAnim'


class DataTypesExtension(Enum):
    SKIN = FilExtension.JSON.value
    SHAPES = FilExtension.JSON.value
    GUIDES = FilExtension.JSON.value
    ASSET_STRUCTURE = FilExtension.JSON.value


class PymonkDataType(object):
    def __init__(self, name, ext):
        self._name = name
        self._ext = ext

    @property
    def name(self):
        return self._name

    @property
    def ext(self):
        return self._ext


SKIN_DATA_TYPE = PymonkDataType(name=DataType.SKIN.value,
                                ext=DataTypesExtension.SKIN.value)
SHAPES_DATA_TYPE = PymonkDataType(name=DataType.SHAPES.value,
                                  ext=DataTypesExtension.SHAPES.value)
GUIDES_DATA_TYPE = PymonkDataType(name=DataType.GUIDES.value,
                                  ext=DataTypesExtension.GUIDES.value)
ASSET_STRUCTURE_DATA_TYPE = PymonkDataType(
        name=DataType.ASSET_STRUCTURE.value,
        ext=DataTypesExtension.ASSET_STRUCTURE.value)


class SkinAction(Enum):
    IMPORT = 'import'
    EXPORT = 'export'
    RESTORE = 'restore'

    VALID_ACTIONS = (IMPORT, EXPORT, RESTORE)


def get_data_type_from_name(name):
    data_types_dict = {DataType.SKIN           : SKIN_DATA_TYPE,
                       DataType.SHAPES         : SHAPES_DATA_TYPE,
                       DataType.GUIDES         : GUIDES_DATA_TYPE,
                       DataType.ASSET_STRUCTURE: ASSET_STRUCTURE_DATA_TYPE}
    return data_types_dict.get(name)
