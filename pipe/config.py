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


class TaskTypes:
    MOD = 'Mod'
    RIG = 'Rig'
    FACIAL = 'Facial'


class DataTypes:
    SKIN = 'skin'
    MODEL = 'model'
    SHAPES = 'shapes'
    FACIAL = 'facial'
    GUIDES = 'guides'
    ASSET_STRUCTURE = 'asset_structure'


class FilExtensions:
    XML = 'xml'
    JSON = 'json'
    MA = 'ma'
    MAYA_ASCII = 'ma'
    OBJ = 'obj'
    DKANIM = 'dkAnim'


class DataTypesExtensions:
    SKIN = FilExtensions.JSON
    SHAPES = FilExtensions.JSON
    GUIDES = FilExtensions.JSON
    ASSET_STRUCTURE = FilExtensions.JSON


class SkinDataType:
    name = DataTypes.SKIN
    ext = DataTypesExtensions.SKIN


class ShapesDataType:
    name = DataTypes.SHAPES
    ext = DataTypesExtensions.SHAPES


class GuidesDataType:
    name = DataTypes.GUIDES
    ext = DataTypesExtensions.GUIDES


class AssetStructureDataType:
    name = DataTypes.ASSET_STRUCTURE
    ext = DataTypesExtensions.ASSET_STRUCTURE


data_types_dict = {DataTypes.SKIN: SkinDataType,
                   DataTypes.SHAPES: ShapesDataType,
                   DataTypes.GUIDES: GuidesDataType,
                   DataTypes.ASSET_STRUCTURE: AssetStructureDataType}

def get_data_type_from_name(name):
    return data_types_dict.get(name)


class SkinActions:
    IMPORT = 'import'
    EXPORT = 'export'
    RESTORE = 'restore'

    VALID_ACTIONS = (IMPORT, EXPORT, RESTORE)
