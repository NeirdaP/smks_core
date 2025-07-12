from smks_core.src.maya.enums import MayaColorName
from smks_core.src.linguistics.naming_conventions.sides import SideName, MIRROR_SIDES

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.nodes.xforms.constants import (
    DEFAULT_ALWAYS_DRAW_ON_TOP_STATE)


class PymonkEnum:
    ROOT = 'root'
    COG = 'cog'
    CUSTOM = 'custom'
    PYCOEUR = 'pycoeur'
    HEAD = 'head'
    PELVIS = 'pelvis'
    EYE = 'eye'
    EYES ='eyes'
    SQUINT = 'squint'
    HIP = 'hip'
    CLAVICLE = 'clavicle'
    ARM = 'arm'
    LEG = 'leg'
    SPINE = 'spine'
    FOOT = 'foot'
    HAND = 'hand'
    TOES = 'toes'
    SOLE = 'sole'
    LIMBS_GRP = 'limbs_grp'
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

    GREY = MayaColorName.GREY
    LIGHT_YELLOW = MayaColorName.LIGHT_YELLOW
    LIGHT_BLUE = MayaColorName.LIGHT_BLUE
    LIGHT_GREEN = MayaColorName.LIGHT_GREEN
    PINK = MayaColorName.PINK.value
    # PymelLimb relative
    MEMBERS_ATTRIBUTE = 'pymonk_component'
    DEFAULT_FK_CONTROLLER = ShapePreset.CIRCLE
    DEFAULT_IK_CONTROLLER = ShapePreset.SQUARE
    DEFAULT_PV_CONTROLLER = ShapePreset.SPHERE
    DEFAULT_EYES_CONTROLLER = ShapePreset.EYES
    DEFAULT_HEAD_CONTROLLER = ShapePreset.SHIFTED_CIRCLE
    CONTROLLER_SCALE_RATIO = 1.2
    CONTROLLER_WIDTH = 2.5
    ALWAYS_DRAW_ON_TOP = DEFAULT_ALWAYS_DRAW_ON_TOP_STATE
    LEADER_CONTROLLER_WIDTH = 1.5
    FOLLOWER_CONTROLLER_WIDTH = 1.0

    EXTENDED_SIDES = list(MIRROR_SIDES) + [SideName.CENTER, ]

    SIDE_TO_COLOR = {SideName.CENTER: MayaColorName.YELLOW,
                     SideName.LEFT  : MayaColorName.BLUE,
                     SideName.RIGHT : MayaColorName.RED}

    MIRROR_FROM_SIDE = {f'{SideName.RIGHT} <- {SideName.LEFT}': SideName.LEFT,
                        f'{SideName.RIGHT} -> {SideName.LEFT}': SideName.RIGHT}
