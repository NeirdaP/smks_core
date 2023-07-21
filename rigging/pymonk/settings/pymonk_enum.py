from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.utils.maya.display import MayaColorNames


class PymonkEnum:
    ROOT = 'root'
    CUSTOM = 'custom'
    EYE = 'eye'
    FOOT = 'foot'
    TOES = 'toes'
    SOLE = 'sole'
    CENTER = 'center'
    EXPLICIT_CENTER = 'explicit_center'
    LEFT = 'left'
    RIGHT = 'right'
    SPECIAL = 'special'
    YELLOW = MayaColorNames.YELLOW
    BLUE = MayaColorNames.BLUE
    GREEN = MayaColorNames.GREEN
    RED = MayaColorNames.RED

    LIMB = 'limb'

    LIMB_SIDES_ENUM_LIST = (LEFT, CENTER, RIGHT)

    GREY = MayaColorNames.GREY
    LIGHT_YELLOW = MayaColorNames.LIGHT_YELLOW
    LIGHT_BLUE = MayaColorNames.LIGHT_BLUE
    LIGHT_GREEN = MayaColorNames.LIGHT_GREEN
    PINK = MayaColorNames.PINK
    # PymelLimb relative
    MEMBERS_ATTRIBUTE = 'pymonk_component'
    ASSET_NAME = 'asset_name'
    DEFAULT_FK_CONTROLLER = ShapePresets.CIRCLE
    DEFAULT_IK_CONTROLLER = ShapePresets.SQUARE
    DEFAULT_PV_CONTROLLER = ShapePresets.SPHERE
    DEFAULT_EYES_CONTROLLER = ShapePresets.EYES
    DEFAULT_HEAD_CONTROLLER = ShapePresets.SHIFTEDCIRCLE
    CONTROLLER_SCALE_RATIO = 1.2
    CONTROLLER_WIDTH = 2.5
    RIBBON_LEADER_CONTROLLER_WIDTH = 1.5
    RIBBON_FOLLOWER_CONTROLLER_WIDTH = 1.0

    SIDES = LEFT, RIGHT
    EXTENDED_SIDES = list(SIDES) + [CENTER, ]

    COLORS = BLUE, RED, YELLOW, GREEN

    SIDE_TO_COLOR = {CENTER: YELLOW,
                     LEFT: BLUE,
                     RIGHT: RED}

    SIDE_TO_COLOR_IK = {CENTER: LIGHT_YELLOW,
                        LEFT: LIGHT_BLUE,
                        RIGHT: PINK}
