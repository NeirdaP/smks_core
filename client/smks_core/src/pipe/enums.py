from enum import Enum


class TaskType(Enum):
    MOD = 'Mod'
    RIG = 'Rig'
    FACIAL = 'Facial'


class DataType(Enum):
    PYMONK_DATA_DIR = 'pymonk_data'
    SKINNING_DATA_DIR = 'skinning_data'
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
