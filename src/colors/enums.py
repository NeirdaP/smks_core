from enum import Enum

from smks_core.src.colors.data_formats import IntegerColor


class CssColor(Enum):
    RED = 'coral'
    YELLOW = 'yellow'
    GREEN = 'palegreen'


class PrefColor(Enum):
    MAYA_WINDOW = IntegerColor(68, 68, 68)  #444444
    MAYA_WINDOW_TEXT = IntegerColor(187, 187, 187)  #bbbbbb
    MAYA_BASE = IntegerColor(43, 43, 43)  #2b2b2b
    MAYA_ALTERNATE_BASE = IntegerColor(46, 46, 46)  #2e2e2e
    MAYA_TEXT = IntegerColor(200, 200, 200)  #c8c8c8
    MAYA_BUTTON = IntegerColor(93, 93, 93)  #5d5d5d
    MAYA_BUTTON_TEXT = IntegerColor(238, 238, 238)  #eeeeee
    MAYA_HIGHLIGHT = IntegerColor(82, 133, 166)  #5285a6
    MAYA_HIGHLIGHTED_TEXT = IntegerColor(255, 255, 255)  #ffffff

    DARK_GREY = IntegerColor(30, 30, 30)
    YELLOW = IntegerColor(255, 255, 10)
    SOFT_YELLOW = IntegerColor(244, 208, 63)  #F4D03F
    LIGHT_YELLOW = IntegerColor(255, 255, 120)
    GREEN = IntegerColor(100, 255, 100)
    MODERN_GREEN = IntegerColor(46, 204, 113)  #2ECC71
    COOL_BLUE = IntegerColor(52, 152, 219)  #3498DB
    BLUE = IntegerColor(50, 200, 255)
    LIGHT_BLUE = IntegerColor(90, 200, 200)
    RED = IntegerColor(255, 140, 90)
    ORANGE_RED = IntegerColor(255, 69, 0)
    WARM_RED = IntegerColor(243, 11, 85)  #D35454
    ORANGE = IntegerColor(255, 150, 50)  #ff9632
    LIGHT_ORANGE = IntegerColor(255, 100, 0)
    REDDISH_ORANGE = IntegerColor(230, 126, 34)  #E67E22
    BLACK = IntegerColor(0, 0, 0)
    WHITE = IntegerColor(255, 255, 255)
