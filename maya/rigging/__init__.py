"""Rigging Lib."""
from enum import Enum

from smks_core.maya.attributes.attribute_types import MULTI_ATTRIBUTE_TYPES
from smks_core.maya.axes import ALL_AXES_VEC
from smks_core.maya.display import MayaColorNames
from smks_core.maya.pymel_tools import PYMEL_TYPE_DICT
from smks_core.maya.naming_conventions.naming_convention import SupaSides
from smks_core.maya.xforms import TRANSFORM_TYPES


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

class RigModes:
    DEFAULT = 0
    PARENT_CONSTRAINT = 0
    CONNECTION = 1


RIG_MODES = ['hierarchy',
             'connection',
             'parentConstraint',
             'pointConstraint',
             'orientConstraint',
             'point and orient']

DEFAULT_COLOR = MayaColorNames.YELLOW
COLORS = {'l': MayaColorNames.BLUE,
          'r': MayaColorNames.RED,
          'c': DEFAULT_COLOR,
          'f': DEFAULT_COLOR,
          'b': DEFAULT_COLOR,
          SupaSides.LEFT: MayaColorNames.BLUE,
          SupaSides.RIGHT: MayaColorNames.RED,
          SupaSides.CENTER: DEFAULT_COLOR,
          SupaSides.EXPLICIT_CENTER: DEFAULT_COLOR,
          SupaSides.SPECIAL_CENTER: MayaColorNames.GREEN}
COLOR_SPECIALS = ('_root_', '_head_', '_prop_')


#  __   ___  ___                ___                         ___  __
# |  \ |__  |__   /\  |  | |     |     \  /  /\  |    |  | |__  /__`
# |__/ |___ |    /~~\ \__/ |___  |      \/  /~~\ |___ \__/ |___ .__/
#
DEFAULT_SCALE = (1,) * 3
DEFAULT_GUIDE_RADIUS = 1.0
DEFAULT_RIG_MODE = str(RIG_MODES[0])
DEFAULT_FFD_RIG_MODE = str(RIG_MODES[1])

#  __   __     ___      ___      ___    __
# /  \ |__) | |__  |\ |  |   /\   |  | /  \ |\ |
# \__/ |  \ | |___ | \|  |  /~~\  |  | \__/ | \|
#
DEFAULT_MAIN_AXIS_INDEX = 1
DEFAULT_UP_AXIS_INDEX = 2
DEFAULT_WORLD_UP_AXIS_INDEX = 1

DEFAULT_WORLD_UP_AXIS = ALL_AXES_VEC[DEFAULT_WORLD_UP_AXIS_INDEX]
DEFAULT_AIM_AXIS = ALL_AXES_VEC[DEFAULT_MAIN_AXIS_INDEX]
DEFAULT_UP_AXIS = ALL_AXES_VEC[DEFAULT_UP_AXIS_INDEX]
ACTOR_DIRECTION = DEFAULT_AIM_AXIS
UP_DICT = {ALL_AXES_VEC[0]: ALL_AXES_VEC[1],
           ALL_AXES_VEC[1]: ALL_AXES_VEC[2],
           ALL_AXES_VEC[2]: ALL_AXES_VEC[0],
           ALL_AXES_VEC[3]: ALL_AXES_VEC[4],
           ALL_AXES_VEC[4]: ALL_AXES_VEC[5],
           ALL_AXES_VEC[5]: ALL_AXES_VEC[3]}


# ___      __   ___  __
#  |  \ / |__) |__  /__`
#  |   |  |    |___ .__/
DEFAULT_TRANSFORM_TYPE = TRANSFORM_TYPES[0]
NON_RESETABLE_ATTRIBUTE_TYPES = list(MULTI_ATTRIBUTE_TYPES)
NON_RESETABLE_ATTRIBUTE_TYPES.append('string')
DEFAULT_SHAPE_TYPE_INDEX = 0

#  __     __   __
# |  \ | /__` |__) |     /\  \ /
# |__/ | .__/ |    |___ /~~\  |
DEFAULT_CONTROLLER = 'Circle'
DEFAULT_FK_CONTROLLER = 'Circle'
DEFAULT_IK_CONTROLLER = 'Square'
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
PM_NON_RESETABLE_ATTRIBUTE_TYPES = [PYMEL_TYPE_DICT.get(_)
                                    for _ in NON_RESETABLE_ATTRIBUTE_TYPES]
