from smks_core.src.maya.enums import MayaColorNames
from smks_core.src.maya.naming_conventions.sides import SideName, MIRROR_SIDES

from smks_core.src.maya.nodes.shapes.presets.enums import ShapePreset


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
    SPECIAL = SideName.SPECIAL_CENTER
    # YELLOW = MayaColorNames.YELLOW
    # BLUE = MayaColorNames.BLUE
    # GREEN = MayaColorNames.GREEN
    # RED = MayaColorNames.RED

    LIMB = 'limb'
    CHILDREN_KEY = 'children'

    LIMB_SIDES_ENUM_LIST = (SideName.LEFT, SideName.CENTER, SideName.RIGHT)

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

    EXTENDED_SIDES = list(MIRROR_SIDES) + [SideName.CENTER, ]

    COLORS = (MayaColorNames.BLUE, MayaColorNames.RED, MayaColorNames.YELLOW,
              MayaColorNames.GREEN)

    SIDE_TO_COLOR = {SideName.CENTER: MayaColorNames.YELLOW,
                     SideName.LEFT  : MayaColorNames.BLUE,
                     SideName.RIGHT : MayaColorNames.RED}

    SIDE_TO_COLOR_IK = {SideName.CENTER: LIGHT_YELLOW,
                        SideName.LEFT  : LIGHT_BLUE,
                        SideName.RIGHT : PINK}

    MIRROR_FROM_SIDE = {f'{SideName.RIGHT} <- {SideName.LEFT}': SideName.LEFT,
                        f'{SideName.RIGHT} -> {SideName.LEFT}': SideName.RIGHT}
