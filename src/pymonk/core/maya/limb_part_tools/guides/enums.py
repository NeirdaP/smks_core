from enum import Enum

from smks_core.src.colors.enums import PrefColor


class GuideType(Enum):
    BASE = 'base'
    SPLIT = 'split'
    TIP = 'tip'
    UP = 'up'


class GuideColor(Enum):
    BASE = PrefColor.MODERN_GREEN.value  # 'green'
    SPLIT = PrefColor.LIGHT_BLUE.value  # 'light blue'
    TIP = PrefColor.SOFT_YELLOW.value  # 'yellow'
    UP = PrefColor.LIGHT_ORANGE.value  # 'orange'
    LOCKED = PrefColor.MAYA_TEXT.value  # 'light grey'
    LOCK_LOC = PrefColor.WARM_RED.value  # 'red'
    CENTER = PrefColor.MODERN_GREEN.value  # 'green'
    EXPLICIT_CENTER = PrefColor.MODERN_GREEN.value  # 'green'
    LEFT = PrefColor.COOL_BLUE.value  # 'light_blue'
    RIGHT = PrefColor.ORANGE_RED.value  # 'orange'
