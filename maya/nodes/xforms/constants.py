import copy

from maya.internal.common.ae.matrix_fields import IDENTITY

from smks_core.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.maya.pymel.virtual_instances.get import get_pm_types

ROTATE_ORDERS = ['xyz',
                 'yzx',
                 'zxy',
                 'xzy',
                 'yxz',
                 'zyx']

# MAYA IDENTITY MATRIX
MAYA_IDENTITY = copy.copy(IDENTITY)


DEFAULT_SCALE = (1,) * 3
PM_TRANSFORM_TYPES = get_pm_types(TRANSFORM_TYPES)
