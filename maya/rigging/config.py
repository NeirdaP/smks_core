from smks_core.maya.attributes.attribute_types import MULTI_ATTRIBUTE_TYPES
from smks_core.maya.axes import ALL_AXES_VEC
from smks_core.maya.pymel_tools import PYMEL_TYPE_DICT
from smks_core.maya.rigging.shapes_lib.config import ShapePresets
from smks_core.maya.xforms import TRANSFORM_TYPES


class RigModes:
    """RigModes used by the Pymonk SkinRigBuilder"""
    DEFAULT = 0
    PARENT_CONSTRAINT = 0
    CONNECTION = 1


RIG_MODES = ['hierarchy',
             'connection',
             'parentConstraint',
             'pointConstraint',
             'orientConstraint',
             'point and orient']

#  __   ___  ___                ___                         ___  __
# |  \ |__  |__   /\  |  | |     |     \  /  /\  |    |  | |__  /__`
# |__/ |___ |    /~~\ \__/ |___  |      \/  /~~\ |___ \__/ |___ .__/
DEFAULT_SCALE = (1,) * 3
DEFAULT_GUIDE_RADIUS = 1.0
DEFAULT_RIG_MODE = str(RIG_MODES[0])
DEFAULT_FFD_RIG_MODE = str(RIG_MODES[1])
DEFAULT_MAIN_AXIS_INDEX = 1
DEFAULT_UP_AXIS_INDEX = 2
DEFAULT_WORLD_UP_AXIS_INDEX = 1

#  __   __     ___      ___      ___    __
# /  \ |__) | |__  |\ |  |   /\   |  | /  \ |\ |
# \__/ |  \ | |___ | \|  |  /~~\  |  | \__/ | \|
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
PM_NON_RESETABLE_ATTRIBUTE_TYPES = [PYMEL_TYPE_DICT.get(_)
                                    for _ in NON_RESETABLE_ATTRIBUTE_TYPES]

#  __     __   __
# |  \ | /__` |__) |     /\  \ /
# |__/ | .__/ |    |___ /~~\  |
DEFAULT_SHAPE_PRESET = 'Circle'
DEFAULT_CONTROLLER = ShapePresets.CIRCLE
DEFAULT_FK_CONTROLLER = ShapePresets.CIRCLE
DEFAULT_IK_CONTROLLER = ShapePresets.SQUARE
DEFAULT_FRAME = ShapePresets.SHIFTEDSQUARE
DEFAULT_FFD_CONTROLLER = ShapePresets.SPHERE
DEFAULT_SIZE = 1.0
DEFAULT_AUTO_COLOR_STATE = True
