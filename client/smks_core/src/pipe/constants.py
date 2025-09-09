from smks_core.src.pipe.enums import SkinAction, TaskType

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
print(f'OPTIONAL_TASK_NAMES: {OPTIONAL_TASK_NAMES}')

SKINNING_DATA_DIR = 'skinning_data'  # Studio defined skinning data folder path
PYMONK_DATA_DIR = 'pymonk_data'  # Studio defined pymonk data folder path
