from smks_core.src.maya.nodes.attributes.constants import MULTI_ATTRIBUTE_TYPES
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigMode, RigModeName
from smks_core.src.python.maths.constants import ALL_AXES_VEC
from smks_core.src.maya.pymel.constants import STR_TO_PYMEL_TYPE_DICT
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset

# RIG_MODES = ['hierarchy',
#              'connection',
#              'parentConstraint',
#              'pointConstraint',
#              'orientConstraint',
#              'point and orient']
RIG_MODES = [RigMode.DEFAULT, RigMode.PARENT_CONSTRAINT, RigMode.CONNECTION,
             RigMode.HIERARCHY]
RIG_MODE_NAMES = [_ for _ in RigModeName]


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
DEFAULT_TRANSFORM_TYPE = MayaXform.TRANSFORM

NON_RESETABLE_ATTRIBUTE_TYPES = list(MULTI_ATTRIBUTE_TYPES)
NON_RESETABLE_ATTRIBUTE_TYPES.append('string')

DEFAULT_SHAPE_TYPE_INDEX = 0
PM_NON_RESETABLE_ATTRIBUTE_TYPES = [STR_TO_PYMEL_TYPE_DICT.get(_)
                                    for _ in NON_RESETABLE_ATTRIBUTE_TYPES]

#  __     __   __
# |  \ | /__` |__) |     /\  \ /
# |__/ | .__/ |    |___ /~~\  |
DEFAULT_SHAPE_TYPE = MayaShapeType.LOCATOR
DEFAULT_SHAPE_PRESET = 'Circle'
DEFAULT_CONTROLLER = ShapePreset.CIRCLE
DEFAULT_FK_CONTROLLER = ShapePreset.CIRCLE
DEFAULT_IK_CONTROLLER = ShapePreset.SQUARE
DEFAULT_FRAME = ShapePreset.SHIFTED_SQUARE
DEFAULT_FFD_CONTROLLER = ShapePreset.SPHERE
DEFAULT_AUTO_COLOR_STATE = True


