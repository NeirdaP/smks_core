from enum import Enum

from smks_core.src.colors.enums import PrefColor


class FkAnimColor(Enum):
    SPECIAL = PrefColor.GREEN.value  # 'green'
    CENTER = PrefColor.YELLOW.value  # 'yellow'
    LEFT = PrefColor.BLUE.value  # 'cool_blue'
    RIGHT = PrefColor.RED.value  # 'orange_red'


class IkAnimColor(Enum):
    SPECIAL = PrefColor.MODERN_GREEN.value  # 'green'
    CENTER = PrefColor.SOFT_YELLOW.value  # 'yellow'
    LEFT = PrefColor.LIGHT_BLUE.value  # 'light_blue'
    RIGHT = PrefColor.PINK.value  # 'pink'
