from enum import Enum

from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.smks_utils.colors import Color


class MayaArgs:
    EDIT = 'edit'
    QUERY = 'query'


class MayaSide:
    CENTER = 'Center'
    LEFT = 'Left'
    RIGHT = 'Right'
    NONE = 'None'


class MayaColorName(Enum):
    GREY = "grey"
    BLACK = "black"
    DARK_GREY = "dark grey"
    LIGHT_GREY = "light grey"
    DARK_RED = "dark red"
    DARK_BLUE = "dark blue"
    BLUE = "blue"
    DARK_GREEN = "dark green"
    DARK_PURPLE = "dark purple"
    FUCHSIA = "fuchsia"
    BROWN = "brown"
    DARK_BROWN = "dark brown"
    BROWN_RED = "brown red"
    RED = "red"
    GREEN = "green"
    FADE_BLUE = "fade blue"
    WHITE = "white"
    YELLOW = "yellow"
    LIGHT_BLUE = "light blue"
    LIGHT_GREEN = "light green"
    PINK = "pink"
    ORANGE = "orange"
    LIGHT_YELLOW = "light yellow"
    FADE_GREEN = "fade green"
    LIGHT_BROWN = "light brown"
    KHAKI = "khaki"
    GRASS_GREEN = "grass green"
    BLUE_GREEN = "blue green"
    TURQUOISE = "turquoise"
    LIGHT_FADE_BLUE = "light fade blue"
    PURPLE = "purple"
    MAUVE = "mauve"


class MayaColor(Enum):
    GREY = Color(0.50, 0.50, 0.50)
    BLACK = Color(0.00, 0.00, 0.00)
    DARK_GREY = Color(0.25, 0.25, 0.25)
    LIGHT_GREY = Color(0.50, 0.50, 0.50)
    DARK_RED = Color(0.61, 0.00, 0.16)
    DARK_BLUE = Color(0.00, 0.02, 0.38)
    BLUE = Color(0.00, 0.00, 1.00)
    DARK_GREEN = Color(0.00, 0.27, 0.10)
    DARK_PURPLE = Color(0.15, 0.00, 0.26)
    FUCHSIA = Color(0.78, 0.00, 0.78)
    BROWN = Color(0.54, 0.28, 0.20)
    DARK_BROWN = Color(0.25, 0.14, 0.12)
    BROWN_RED = Color(0.60, 0.15, 0.00)
    RED = Color(1.00, 0.00, 0.00)
    GREEN = Color(0.00, 1.00, 0.00)
    FADE_BLUE = Color(0.00, 0.25, 0.60)
    WHITE = Color(1.00, 1.00, 1.00)
    YELLOW = Color(1.00, 1.00, 0.00)
    LIGHT_BLUE = Color(0.39, 0.86, 1.00)
    LIGHT_GREEN = Color(0.26, 1.00, 0.64)
    PINK = Color(1.00, 0.69, 0.69)
    ORANGE = Color(0.89, 0.67, 0.47)
    LIGHT_YELLOW = Color(1.00, 1.00, 0.39)
    FADE_GREEN = Color(0.00, 0.60, 0.33)
    LIGHT_BROWN = Color(0.63, 0.42, 0.19)
    KHAKI = Color(0.62, 0.63, 0.19)
    GRASS_GREEN = Color(0.41, 0.63, 0.19)
    BLUE_GREEN = Color(0.19, 0.63, 0.36)
    TURQUOISE = Color(0.19, 0.63, 0.63)
    LIGHT_FADE_BLUE = Color(0.19, 0.40, 0.63)
    PURPLE = Color(0.43, 0.19, 0.63)
    MAUVE = Color(0.63, 0.19, 0.42)


class RigMode(Enum):
    """Types of RigModes"""
    PARENT_CONSTRAINT = 0
    LOCAL = 1
    HIERARCHY = 2


class RigModeName(Enum):
    HIERARCHY = 'hierarchy'
    CONNECTION = 'connection'
    PARENT_CONSTRAINT = MayaXform.PARENT_CONSTRAINT.value
    POINT_CONSTRAINT = MayaXform.POINT_CONSTRAINT.value
    ORIENT_CONSTRAINT = MayaXform.ORIENT_CONSTRAINT.value
    POINT_AND_ORIENT = 'point_and_orient'


class AnimTypes:
    FK = 'fk'
    IK = 'ik'
    BLEND = 'blend'
    BEND = 'bend'
    MICRO = 'micro'
    SWITCH = 'switch'
    SPECIAL = 'special'


class MirrorMethod(Enum):
    MAYA_MIRROR_JOINT_BEHAVIOR = 0
    MAYA_MIRROR_JOINT_ORIENTATION = 1
    LEFT_HANDED_MIRROR = 2


class MirrorPlane(Enum):
    X = 'YZ'
    Y = 'XZ'
    Z = 'XY'
