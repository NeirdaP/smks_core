from .data_formats import Vector3, Vector2


# region 2D Vectors
AXES_VEC_2D = [Vector2(int(i == 0), int(i == 1)) for i in range(2)]
NEG_AXES_VEC_2D = [Vector2(-v.x, -v.y) for v in AXES_VEC_2D]
ALL_AXES_VEC_2D = AXES_VEC_2D + NEG_AXES_VEC_2D
# endregion

# region 3D Vectors
AXES_VEC = [Vector3(int(i == 0), int(i == 1), int(i == 2)) for i in range(3)]
NEG_AXES_VEC = [Vector3(-v.x, -v.y, -v.z) for v in AXES_VEC]
ALL_AXES_VEC = AXES_VEC + NEG_AXES_VEC
MIRROR_VECTOR = Vector3(-1, 1, 1)
NEGATE_VECTOR = Vector3(-1, -1, -1)
OPTIONAL_AXES_VEC = (None, ) + tuple(AXES_VEC)
# endregion
DEFAULT_MIRROR_PLANE = Vector3(1, 0, 0)
