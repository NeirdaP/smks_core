# Local Relative Imports
import os

# Core - Maya
from smks_core.src.maya.naming_conventions.constants import (
    LENGTH_PUPPET_NAMESPACE)

# Local Relative Imports
from .enums import SkinAction, TaskType, FilExtension, DataTypesExtension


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


VALID_ACTIONS = (SkinAction.IMPORT, SkinAction.EXPORT, SkinAction.RESTORE)
TASK_NAMES = [_.value for _ in TaskType]
OPTIONAL_TASK_NAMES = list(TASK_NAMES)
OPTIONAL_TASK_NAMES.insert(0, 'None')
LENGTH_PUPPET_FILE_NAME = f'{LENGTH_PUPPET_NAMESPACE}.{FilExtension.MA}'
LENGTH_PUPPET_FILE_PATH = os.path.join('L:', os.path.sep, 'RIGBANK',
                                       LENGTH_PUPPET_NAMESPACE,
                                       LENGTH_PUPPET_FILE_NAME)
SKIN_DATA_EXT = DataTypesExtension.SKIN
SHAPES_DATA_EXT = DataTypesExtension.SHAPES
GUIDES_DATA_EXT = DataTypesExtension.GUIDES
ASSET_STRUCTURE_DATA_EXT = DataTypesExtension.ASSET_STRUCTURE
