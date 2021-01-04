"""Rigging Lib."""
# import copy
from smks_core.utils.maya import lib


#  __  __                     _____
# |  \/  | __ _ _   _  __ _  |_   _|   _ _ __   ___  ___
# | |\/| |/ _` | | | |/ _` |   | || | | | '_ \ / _ \/ __|
# | |  | | (_| | |_| | (_| |   | || |_| | |_) |  __/\__ \
# |_|  |_|\__,_|\__, |\__,_|   |_| \__, | .__/ \___||___/
#               |___/              |___/|_|
#  __     __   __          __
# |__) | / _` / _` | |\ | / _`
# |  \ | \__> \__> | | \| \__>
#
SIDE_INDEX = 0

RIG_MODES = [
    'hierarchy',
    'connection',
    'parentConstraint',
    'pointConstraint',
    'orientConstraint',
    'point and orient'
]

SIDES = 'lrc'
DEFAULT_COLOR = 'yellow'
COLORS = {
    'l': 'blue',
    'r': 'red',
    'c': DEFAULT_COLOR,
    'f': DEFAULT_COLOR,
    'b': DEFAULT_COLOR,
    'special': 'green'
}
COLOR_SPECIALS = (
    '_root_',
    '_head_'
)


#  __   ___  ___                ___                         ___  __
# |  \ |__  |__   /\  |  | |     |     \  /  /\  |    |  | |__  /__`
# |__/ |___ |    /~~\ \__/ |___  |      \/  /~~\ |___ \__/ |___ .__/

DEFAULT_RIG_MODE = str(RIG_MODES[0])
DEFAULT_FFD_RIG_MODE = str(RIG_MODES[1])

#  __   __     ___      ___      ___    __
# /  \ |__) | |__  |\ |  |   /\   |  | /  \ |\ |
# \__/ |  \ | |___ | \|  |  /~~\  |  | \__/ | \|
#
DEFAULT_DIRECTION = lib.ALL_AXES_VEC[0]
ACTOR_DIRECTION = lib.ALL_AXES_VEC[1]

UP_DICT = {
    (1, 0, 0): (0, 0, 1),
    (0, 1, 0): (1, 0, 0),
    (0, 0, 1): (0, 1, 0),
    (-1, 0, 0): (0, 0, -1),
    (0, -1, 0): (-1, 0, 0),
    (0, 0, -1): (0, -1, 0),
}

# ___      __   ___  __
#  |  \ / |__) |__  /__`
#  |   |  |    |___ .__/
#
DEFAULT_TRANSFORM_TYPE = lib.TRANSFORM_TYPES[0]
NON_RESETABLE_ATTRIBUTE_TYPES = list(lib.MULTI_ATTRIBUTE_TYPES)
NON_RESETABLE_ATTRIBUTE_TYPES.append('string')

#  __     __   __
# |  \ | /__` |__) |     /\  \ /
# |__/ | .__/ |    |___ /~~\  |
#
DEFAULT_CONTROLLER = 'Circle'
DEFAULT_FFD_CONTROLLER = 'Sphere'
DEFAULT_SIZE = 1.0
DEFAULT_AUTO_COLOR_STATE = True

#  ____        __  __      _   _____
# |  _ \ _   _|  \/  | ___| | |_   _|   _ _ __   ___  ___
# | |_) | | | | |\/| |/ _ \ |   | || | | | '_ \ / _ \/ __|
# |  __/| |_| | |  | |  __/ |   | || |_| | |_) |  __/\__ \
# |_|    \__, |_|  |_|\___|_|   |_| \__, | .__/ \___||___/
#        |___/                      |___/|_|
PM_NON_RESETABLE_ATTRIBUTE_TYPES = [
    lib.PYMEL_TYPE_DICT.get(_) for _ in NON_RESETABLE_ATTRIBUTE_TYPES]

#                         __
# |\ |  /\   |\/| | |\ | / _`
# | \| /~~\  |  | | | \| \__>
#
# RESET_ATTR_NAME = 'resetAttr'
# SKIN_ATTR_NAME = 'skin_dict'
# DEFAULT_CAM_NAME = 'supa_cam'
# MULT_ATTR = 'mult'
# DEFAULT_BLEND_ATTR = 'auto_roll'
# GLOBAL_ANIM_SELECTION_SET = 'all_anim_set'


# _NAMING_CONVENTION = {
#     'Automonk': {
#         'side': {
#             'front': 'f',
#             'back': 'b',
#             'left': 'l',
#             'right': 'r',
#             'middle': 'c',
#         },
#         'item_type': {
#             'locator': 'loc',
#             'joint': 'skin',
#             'skin_joint': 'skin',
#             'base_joint': 'jnt',
#             'controller': 'anim',
#             'guide': 'guide',
#             'transform': 'null',
#             'rivet': 'rivet',
#             'setRange': 'setRange',
#             'multDoubleLinear': 'mult',
#             'multiplyDivide': 'md',
#             'addDoubleLinear': 'add',
#             'camera': 'supa_cam',
#         },
#         'attribute': {
#             'reset': 'resetAttr',
#             'skin': 'skin_dict',
#             'multiply': 'mult',
#             'roll': 'auto_roll',
#         },
#         'set': {
#             'all_controllers': 'all_anim_set',
#         },
#     },
#     'Karlab': {
#         'item_type': {
#             'controller': 'ctrl',
#         },
#         'set': {
#             'all_controllers': 'all_ctrl_set',
#         },
#     },
#     'Advanced_Skeleton': {
#         'side': {
#             'left': 'L',
#             'right': 'R',
#             'middle': 'M',
#             'front': 'F',
#             'back': 'B',
#         },
#     },
#     'Rabbids': {
#         'side': {
#             'left': 'L',
#             'right': 'R',
#         },
#         'side_particle': 'suffix',
#         'type_particle': 'prefix',
#     }
# }

# DEFAULT_CAM_NAME = _NAMING_CONVENTION.get(
#     'Automonk').get('item_type').get('camera')
# SKIN_ATTR_NAME = _NAMING_CONVENTION.get(
#     'Automonk').get('attribute').get('skin')


# def get_naming_conventions():
#     naming_conventions = _NAMING_CONVENTION.keys()
#     return sorted(naming_conventions)


# def get_naming_convention(naming_fashion):
#     return copy.deepcopy(_NAMING_CONVENTION.get(naming_fashion))
