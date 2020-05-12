"""Pipe Lib Module."""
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
