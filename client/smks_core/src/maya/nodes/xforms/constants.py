import copy

from maya.api.OpenMaya import MMatrix

from smks_core.src.maths.vectors.data_formats import Vector3
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.pymel.virtual_instances.get import get_pm_types


IDENTITY = list(MMatrix())

ROTATE_ORDERS = ['xyz',
                 'yzx',
                 'zxy',
                 'xzy',
                 'yxz',
                 'zyx']

# MAYA IDENTITY MATRIX
MAYA_IDENTITY = copy.copy(IDENTITY)

LEFT_HANDED_TRANSFORMATION_MATRIX = [-1.0, 0.0, 0.0, 0.0,
                                     0.0, 1.0, 0.0, 0.0,
                                     0.0, 0.0, 1.0, 0.0,
                                     0.0, 0.0, 0.0, 1.0]


DEFAULT_SCALE = Vector3(1, 1, 1)

DEFAULT_ALWAYS_DRAW_ON_TOP_STATE = False
PM_TRANSFORM_TYPES = get_pm_types(TRANSFORM_TYPES)
