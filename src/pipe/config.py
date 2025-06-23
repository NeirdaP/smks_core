from enum import Enum


# Geometry suffix
RESULT_PART = 'RESULT'
CLEAN_SUFFIX = 'clean_backup'
CLEAN_BACKUP_GRP = '_'.join([CLEAN_SUFFIX, 'grp'])
RIG_ROOT_GRP = 'rig_root_grp'
MSH_GRP = 'msh_grp'
VRAY_ATTR = 'vrayUserAttributes'  # OBSOLETE


# Sets
HIDE_SET_NAME = 'hide_set'
HEAD_CHILDREN_SET_NAME = 'head_children_set'
RESULTS_SET_NAME = 'results_set'  # Facial Set
ALL_SKIN_SET = 'all_skin_set'


# Kabaret Asset Types
ASSET_TYPES = ('CHARS', 'PROPS', 'CAMS', 'SETS')
# Namespaces
FACIAL_NS = 'facial'
project_settings = {'minus': {'NS': ('CHARS', 'PROPS', 'CAM'), }, }
MINUS_NS = project_settings.get('minus').get('NS')


class TaskType(Enum):
    MOD = 'Mod'
    RIG = 'Rig'
    FACIAL = 'Facial'


class DataType(Enum):
    SKIN = 'skin'
    MODEL = 'models'
    GUIDE_JOINTS_SHAPE = 'guide_joints_shape'
    ANIMS_SHAPE = 'anims_shape'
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


class SkinAction:
    IMPORT = 'import'
    EXPORT = 'export'
    RESTORE = 'restore'

VALID_ACTIONS = (SkinAction.IMPORT, SkinAction.EXPORT, SkinAction.RESTORE)
