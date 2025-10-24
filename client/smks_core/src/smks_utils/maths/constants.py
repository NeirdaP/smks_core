# 2D -------------------------------------------------------------------------
import math

from .vectors.data_formats import Vector3, Vector2

PI = math.pi

SIGNS = (1, -1)

AXES_2D = tuple('xy')
NEG_AXES_2D = ['-' + a for a in AXES_2D]

ALL_AXES_2D = tuple(list(AXES_2D) + list(NEG_AXES_2D))

AXES_VEC_2D = []
NEG_AXES_VEC_2D = []
for i, a in enumerate(AXES_2D):
    str_repr = '{0:02b}'.format(2 >> i)
    axis = Vector2(*[int(x) for x in list(str_repr)])
    neg_axis = Vector2(*[x * -1 for x in axis])
    AXES_VEC_2D.append(axis)
    NEG_AXES_VEC_2D.append(neg_axis)
ALL_AXES_VEC_2D = AXES_VEC_2D + NEG_AXES_VEC_2D


# 3D -------------------------------------------------------------------------
AXES = list(AXES_2D)
AXES.append('z')
AXES: tuple[str, str, str] = tuple(AXES)

NEG_AXES = ['-' + a for a in AXES]

ALL_AXES = tuple(list(AXES) + list(NEG_AXES))

AXES_VEC = []
NEG_AXES_VEC = []
for i, a in enumerate(AXES):
    str_repr = '{0:03b}'.format(4 >> i)
    axis = Vector3(*[int(x) for x in list(str_repr)])
    neg_axis = Vector3(*[x * -1 for x in axis])
    AXES_VEC.append(axis)
    NEG_AXES_VEC.append(neg_axis)
ALL_AXES_VEC = AXES_VEC + NEG_AXES_VEC
MIRROR_PLANES = ('yz', 'xz', 'xy')

DEFAULT_MIRROR_PLANE = Vector3(1, 0, 0)

OPTIONAL_AXES_VEC = (None, ) + tuple(AXES_VEC)
OPTIONAL_MIRROR_PLANES = ('none', ) + MIRROR_PLANES
MIRROR_VECTOR = Vector3(-1, 1, 1)
NEGATE_VECTOR = Vector3(-1, -1, -1)
