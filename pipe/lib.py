"""Pipe Lib Module."""
import os

# Modelling
OBJ_EXPORT_PATH = os.path.join('E:', os.path.sep, 'TPS')
CLEAN_SUFFIX = 'clean_backup'
CLEAN_BACKUP_GRP = '_'.join([CLEAN_SUFFIX, 'grp'])

# Rigging
SKIN_DATA_FOLDER_NAME = 'skin'

# DEFALT_VERSION = 'valid'
# DEFAULT_SCENE_TYPE = 'skin'

# Lighting settings
VRAY_ATTR = 'vrayUserAttributes'
MSH_GRP = 'msh_grp'

# Facial -> Setup settings
RESULTS_SET_NAME = 'results_set'
RESULT_PART = 'RESULT'
HIDE_SET_NAME = 'hide_set'
HEAD_CHILDREN_SET_NAME = 'head_children_set'

# per project settings
project_settings = {
    'minus': {
        'NS': ('CHARS', 'PROPS', 'CAM'),
    },
}

ASSET_TYPES = ('CHARS', 'PROPS', 'CAMS', 'SETS')

# Namespace settings
FACIAL_NS = 'facial'
MINUS_NS = project_settings.get('minus').get('NS')

# Golaem attributes
GLM_SUFFIX = 'glm'
SKIN_DATA_EXT = 'json'
