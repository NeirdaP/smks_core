from smks_core.maya.enums import MayaColorNames
from smks_core.maya.naming_conventions.enums import SupaSide
from smks_core.maya.naming_conventions.constants import MIRROR_SIDES

from smks_core.maya.nodes.shapes.presets.enums import ShapePreset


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
    # CENTER = 'center'
    # EXPLICIT_CENTER = 'explicit_center'
    # LEFT = SupaSide.LEFT
    # RIGHT = SupaSide.RIGHT
    SPECIAL = SupaSide.SPECIAL_CENTER
    # YELLOW = MayaColorNames.YELLOW
    # BLUE = MayaColorNames.BLUE
    # GREEN = MayaColorNames.GREEN
    # RED = MayaColorNames.RED

    LIMB = 'limb'
    CHILDREN_KEY = 'children'

    LIMB_SIDES_ENUM_LIST = (SupaSide.LEFT, SupaSide.CENTER, SupaSide.RIGHT)

    GREY = MayaColorNames.GREY
    LIGHT_YELLOW = MayaColorNames.LIGHT_YELLOW
    LIGHT_BLUE = MayaColorNames.LIGHT_BLUE
    LIGHT_GREEN = MayaColorNames.LIGHT_GREEN
    PINK = MayaColorNames.PINK
    # PymelLimb relative
    MEMBERS_ATTRIBUTE = 'pymonk_component'
    DEFAULT_FK_CONTROLLER = ShapePreset.CIRCLE
    DEFAULT_IK_CONTROLLER = ShapePreset.SQUARE
    DEFAULT_PV_CONTROLLER = ShapePreset.SPHERE
    DEFAULT_EYES_CONTROLLER = ShapePreset.EYES
    DEFAULT_HEAD_CONTROLLER = ShapePreset.SHIFTEDCIRCLE
    CONTROLLER_SCALE_RATIO = 1.2
    CONTROLLER_WIDTH = 2.5
    LEADER_CONTROLLER_WIDTH = 1.5
    FOLLOWER_CONTROLLER_WIDTH = 1.0

    EXTENDED_SIDES = list(MIRROR_SIDES) + [SupaSide.CENTER, ]

    COLORS = (MayaColorNames.BLUE, MayaColorNames.RED, MayaColorNames.YELLOW,
              MayaColorNames.GREEN)

    SIDE_TO_COLOR = {SupaSide.CENTER: MayaColorNames.YELLOW,
                     SupaSide.LEFT: MayaColorNames.BLUE,
                     SupaSide.RIGHT: MayaColorNames.RED}

    SIDE_TO_COLOR_IK = {SupaSide.CENTER: LIGHT_YELLOW,
                        SupaSide.LEFT: LIGHT_BLUE,
                        SupaSide.RIGHT: PINK}

    MIRROR_FROM_SIDE = {f'{SupaSide.RIGHT} <- {SupaSide.LEFT}': SupaSide.LEFT,
                        f'{SupaSide.RIGHT} -> {SupaSide.LEFT}': SupaSide.RIGHT}
