from enum import Enum

from smks_core.src.smks_utils.colors.data_formats import Color


class PrefColor(Enum):
    MAYA_WINDOW = Color(68, 68, 68)  #444444
    MAYA_WINDOW_TEXT = Color(187, 187, 187)  #bbbbbb
    MAYA_BASE = Color(43, 43, 43)  #2b2b2b
    MAYA_ALTERNATE_BASE = Color(46, 46, 46)  #2e2e2e
    MAYA_TEXT = Color(200, 200, 200)  #c8c8c8
    MAYA_BUTTON = Color(93, 93, 93)  #5d5d5d
    MAYA_BUTTON_TEXT = Color(238, 238, 238)  #eeeeee
    MAYA_HIGHLIGHT = Color(82, 133, 166)  #5285a6
    MAYA_HIGHLIGHTED_TEXT = Color(255, 255, 255)  #ffffff

    DARK_GREY = Color(30, 30, 30)
    LIGHT_GREY = Color(128, 128, 128)
    YELLOW = Color(255, 255, 10)
    SOFT_YELLOW = Color(244, 208, 63)  #F4D03F
    LIGHT_YELLOW = Color(255, 255, 120)
    GREEN = Color(100, 255, 100)
    MODERN_GREEN = Color(46, 204, 113)  #2ECC71
    COOL_BLUE = Color(52, 152, 219)  #3498DB
    BLUE = Color(50, 200, 255)
    LIGHT_BLUE = Color(90, 200, 200)
    DARK_BLUE = Color(0.02871886268, 0.01588505879, 0.1857383549)  #07042F
    PINK = Color(255, 150, 209)  #ff96d1
    RED = Color(255, 140, 90)
    ORANGE_RED = Color(255, 69, 0)
    WARM_RED = Color(240, 71, 71)  #D35454
    ORANGE = Color(255, 150, 50)  #ff9632
    LIGHT_ORANGE = Color(255, 100, 0)
    REDDISH_ORANGE = Color(230, 126, 34)  #E67E22
    BLACK = Color(0, 0, 0)
    WHITE = Color(255, 255, 255)


class CssColor(Enum):
    RED = 'coral'
    YELLOW = 'yellow'
    GREEN = (f'rgb('
             f'{PrefColor.GREEN.value.as_int[0]}, '
             f'{PrefColor.GREEN.value.as_int[1]},'
             f'{PrefColor.GREEN.value.as_int[2]}'
             f')')


class AxisColor(Enum):
    X = PrefColor.WARM_RED.value
    Y = PrefColor.MODERN_GREEN.value
    Z = PrefColor.COOL_BLUE.value
