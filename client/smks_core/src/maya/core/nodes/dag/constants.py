import copy

from maya.api.OpenMaya import MMatrix

from smks_core.src.smks_utils.maths import Vector3

# Local Relative Imports
from .transforms.enums import MayaXform

IDENTITY = list(MMatrix())

# MAYA IDENTITY MATRIX
MAYA_IDENTITY: list[float] = copy.copy(IDENTITY)

LEFT_HANDED_TRANSFORMATION_MATRIX = [-1.0, 0.0, 0.0, 0.0,
                                     0.0, 1.0, 0.0, 0.0,
                                     0.0, 0.0, 1.0, 0.0,
                                     0.0, 0.0, 0.0, 1.0]

DEFAULT_SCALE = Vector3(1, 1, 1)

DEFAULT_ALWAYS_DRAW_ON_TOP_STATE = False
TYPED_TRANSFORMS_TYPES = (MayaXform.TRANSFORM, MayaXform.JOINT)
TYPED_OPTIONAL_TRANSFORMS_TYPES = (None, ) + TYPED_TRANSFORMS_TYPES
TRANSFORM_TYPES = tuple(_.value for _ in TYPED_TRANSFORMS_TYPES)
OPTIONAL_TRANSFORM_TYPES = ('none', ) + TRANSFORM_TYPES
