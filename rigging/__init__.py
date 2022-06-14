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
    '_head_',
    '_prop_'
)


#  __   ___  ___                ___                         ___  __
# |  \ |__  |__   /\  |  | |     |     \  /  /\  |    |  | |__  /__`
# |__/ |___ |    /~~\ \__/ |___  |      \/  /~~\ |___ \__/ |___ .__/
#
DEFAULT_SCALE = (1,) * 3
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
DEFAULT_FRAME = 'ShiftedSquare'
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
