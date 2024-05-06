from smks_core.maya.display import MayaColorNames
from smks_core.maya.naming_conventions.naming_convention import SupaSides

from smks_core.maya.rigging.shapes_lib.config import ShapePresets


class PymonkEnum:
    ROOT = 'root'
    CUSTOM = 'custom'
    PYCOEUR = 'pycoeur'
    HEAD = 'head'
    PELVIS = 'pelvis'
    EYE = 'eye'
    HIP = 'hip'
    CLAVICLE = 'clavicle'
    ARM = 'arm'
    LEG = 'leg'
    FOOT = 'foot'
    HAND = 'hand'
    TOES = 'toes'
    SOLE = 'sole'
    CENTER = 'center'
    # EXPLICIT_CENTER = 'explicit_center'
    LEFT = SupaSides.LEFT
    RIGHT = SupaSides.RIGHT
    SPECIAL = SupaSides.SPECIAL_CENTER
    YELLOW = MayaColorNames.YELLOW
    BLUE = MayaColorNames.BLUE
    GREEN = MayaColorNames.GREEN
    RED = MayaColorNames.RED

    LIMB = 'limb'
    CHILDREN_KEY = 'children'

    LIMB_SIDES_ENUM_LIST = (LEFT, CENTER, RIGHT)

    GREY = MayaColorNames.GREY
    LIGHT_YELLOW = MayaColorNames.LIGHT_YELLOW
    LIGHT_BLUE = MayaColorNames.LIGHT_BLUE
    LIGHT_GREEN = MayaColorNames.LIGHT_GREEN
    PINK = MayaColorNames.PINK
    # PymelLimb relative
    MEMBERS_ATTRIBUTE = 'pymonk_component'
    DEFAULT_FK_CONTROLLER = ShapePresets.CIRCLE
    DEFAULT_IK_CONTROLLER = ShapePresets.SQUARE
    DEFAULT_PV_CONTROLLER = ShapePresets.SPHERE
    DEFAULT_EYES_CONTROLLER = ShapePresets.EYES
    DEFAULT_HEAD_CONTROLLER = ShapePresets.SHIFTEDCIRCLE
    CONTROLLER_SCALE_RATIO = 1.2
    CONTROLLER_WIDTH = 2.5
    LEADER_CONTROLLER_WIDTH = 1.5
    FOLLOWER_CONTROLLER_WIDTH = 1.0

    MIRROR_SIDES = SupaSides.MIRROR_SIDES
    EXTENDED_SIDES = list(MIRROR_SIDES) + [CENTER, ]

    COLORS = BLUE, RED, YELLOW, GREEN

    SIDE_TO_COLOR = {CENTER: YELLOW,
                     LEFT: BLUE,
                     RIGHT: RED}

    SIDE_TO_COLOR_IK = {CENTER: LIGHT_YELLOW,
                        LEFT: LIGHT_BLUE,
                        RIGHT: PINK}

    MIRROR_FROM_SIDE = {f'{RIGHT} <- {LEFT}': LEFT,
                        f'{RIGHT} -> {LEFT}': RIGHT}
