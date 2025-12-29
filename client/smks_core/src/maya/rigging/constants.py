# Core - Maths
from collections import OrderedDict

from smks_core.src.maya.core.enums import MayaColor
from smks_core.src.smks_utils.colors import PrefColor
from smks_core.src.smks_utils.maths import ALL_AXES_VEC

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.constants import (
    MULTI_ATTRIBUTE_TYPES)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import (RigMode, RigModeName, AnimTypes)
from smks_core.src.smks_utils.linguistics.english.enums import Side, SideName

RIG_MODES = [RigMode.DEFAULT, RigMode.PARENT_CONSTRAINT, RigMode.CONNECTION,
             RigMode.HIERARCHY]
RIG_MODE_NAMES = list(RigModeName)
RIG_MODE_INDEX = {mode: i for i, mode in enumerate(RigModeName)}


#  __   ___  ___                ___                         ___  __
# |  \ |__  |__   /\  |  | |     |     \  /  /\  |    |  | |__  /__`
# |__/ |___ |    /~~\ \__/ |___  |      \/  /~~\ |___ \__/ |___ .__/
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

NON_RESETABLE_ATTRIBUTE_TYPES = list(MULTI_ATTRIBUTE_TYPES) + ['string']

DEFAULT_SHAPE_TYPE_INDEX = 0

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

ANIM_TYPES = (AnimTypes.FK, AnimTypes.IK, AnimTypes.BLEND, AnimTypes.MICRO,
              AnimTypes.SWITCH, AnimTypes.SPECIAL)
SIDE_NAMES = (SideName.LEFT, SideName.CENTER, SideName.RIGHT)
MAYA_RGB_COLORS = OrderedDict(
    [(AnimTypes.FK, OrderedDict([
        (SideName.LEFT, PrefColor.BLUE.value),  # (-0.89, -0.41, 4.14)
        (SideName.CENTER, PrefColor.YELLOW.value),  #(1.0, 1.0, 0.0))
        (SideName.RIGHT, PrefColor.RED.value)  # (1.3, 0.04, 0.01)
    ])),
     (AnimTypes.IK, OrderedDict([
         (SideName.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.0, 1.0, 1.0)
         (SideName.CENTER, PrefColor.LIGHT_YELLOW.value),  # (7.04, 7.59, 0.03)
         (SideName.RIGHT, PrefColor.PINK.value)])),  # (1.76, 0.36, 0.33)
     (AnimTypes.BLEND, OrderedDict([
         (SideName.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.0, 1.0, 1.0)
         (SideName.CENTER, PrefColor.LIGHT_YELLOW.value),  # (7.04, 7.59, 0.03)
         (SideName.RIGHT, PrefColor.PINK.value)  # (1.76, 0.36, 0.33)
     ])),
     (AnimTypes.BEND, OrderedDict([
         (SideName.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.0, 1.0, 1.0)
         (SideName.CENTER, PrefColor.LIGHT_YELLOW.value),  # (7.04, 7.59, 0.03)
         (SideName.RIGHT, PrefColor.PINK.value)  # (1.76, 0.36, 0.33)
     ])),
     (AnimTypes.MICRO, OrderedDict([
         (SideName.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.19, 0.31, 0.49)
         (SideName.CENTER, PrefColor.LIGHT_YELLOW.value),  # (0.37, 0.32, 0.05)
         (SideName.RIGHT, PrefColor.PINK.value)])  # (0.74, 0.17, 0.13))
      ),
     (AnimTypes.SWITCH, OrderedDict([
         (SideName.LEFT, PrefColor.LIGHT_BLUE.value),  # (0.49, 7.7, 4.43)
         (SideName.CENTER, PrefColor.LIGHT_YELLOW.value),  # (6.56, 8.31, 0.01)
         (SideName.RIGHT, PrefColor.PINK.value)  # (2.77, 0.6, 0.57)
     ])),
     (AnimTypes.SPECIAL, OrderedDict([
         (SideName.LEFT, PrefColor.COOL_BLUE.value),  # (0.31, 0.21, 6.05)
         (SideName.CENTER, PrefColor.GREEN.value),  # (0.0, 1.0, 0.0)
         (SideName.RIGHT, PrefColor.REDDISH_ORANGE.value)  # (1.66, 0.27, 0.15)
     ]))])
DEFAULT_COLOR = MayaColor.YELLOW.value
COLORS = {'l'                     : MayaColor.BLUE.value,
          'r'                     : MayaColor.RED.value,
          'c'                     : DEFAULT_COLOR,
          'f'                     : DEFAULT_COLOR,
          'b'                     : DEFAULT_COLOR,
          SideName.LEFT           : MayaColor.BLUE.value,
          SideName.RIGHT          : MayaColor.RED.value,
          SideName.CENTER         : DEFAULT_COLOR,
          SideName.EXPLICIT_CENTER: DEFAULT_COLOR,
          SideName.SPECIAL_CENTER : MayaColor.GREEN.value}
COLOR_SPECIALS = ('_root_', '_head_', '_prop_')
