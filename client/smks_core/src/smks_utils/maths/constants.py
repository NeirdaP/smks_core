import math

from smks_core.src.smks_utils.maths.enums import Sign

# region Pi
PI = math.pi
# endregion

# region signs
SIGNS = (Sign.POSITIVE.value, Sign.NEGATIVE.value)
# endregion

# region 2D Axes
AXES_2D = ('x', 'y')
NEG_AXES_2D = tuple(f'-{a}' for a in AXES_2D)  # ('-x', '-y')
ALL_AXES_2D = AXES_2D + NEG_AXES_2D  # ('x', 'y', '-x', '-y')
# endregion

# region 3D axes
AXES = AXES_2D + ('z',)   # ('x', 'y', 'z')
SHEAR_CHANNELS = ("xy", "xz", "yz")
NEG_AXES = tuple(f'-{a}' for a in AXES)  # ('-x', '-y', '-z')
ALL_AXES = AXES + NEG_AXES  # ('x', 'y', 'z', '-x', '-y', '-z')
# endregion

# region planes
MIRROR_PLANES = ('yz', 'xz', 'xy')
OPTIONAL_MIRROR_PLANES = ('none', ) + MIRROR_PLANES
# endregion
