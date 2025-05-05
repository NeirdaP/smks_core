from enum import Enum

from smks_core.src.colors.enums import PrefColor


class Category(Enum):
    GUIDE = 'Guide'
    POST_GUIDE = 'PostGuide'
    MOD = 'Mod'
    RIG = 'Rig'
    POST_RIG = 'PostRig'


class GuideColorName:
    BASE = PrefColor.MODERN_GREEN.value  # 'green'
    SPLIT = PrefColor.LIGHT_BLUE  # 'light blue'
    TIP = PrefColor.SOFT_YELLOW  # 'yellow'
    UP = PrefColor.LIGHT_ORANGE.value  # 'orange'
    LOCKED = PrefColor.MAYA_TEXT.value  # 'light grey'
    LOCK_LOC = PrefColor.WARM_RED.value  # 'red'
    CENTER = PrefColor.MODERN_GREEN.value  # 'green'
    LEFT = PrefColor.COOL_BLUE.value  # 'light_blue'
    RIGHT = PrefColor.ORANGE_RED.value  # 'orange'
