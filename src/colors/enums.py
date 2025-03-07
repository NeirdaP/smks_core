from enum import Enum


class CssColor(Enum):
    RED = 'coral'
    YELLOW = 'yellow'
    GREEN = 'palegreen'


class RGBColor(Enum):
    MAYA_WINDOW = (68, 68, 68)  #444444
    MAYA_WINDOW_TEXT = (187, 187, 187)  #bbbbbb
    MAYA_BASE = (43, 43, 43)  #2b2b2b
    MAYA_ALTERNATE_BASE = (46, 46, 46)  #2e2e2e
    MAYA_TEXT = (200, 200, 200)  #c8c8c8
    MAYA_BUTTON = (93, 93, 93)  #5d5d5d
    MAYA_BUTTON_TEXT = (238, 238, 238)  #eeeeee
    MAYA_HIGHLIGHT = (82, 133, 166)  #5285a6
    MAYA_HIGHLIGHTED_TEXT = (255, 255, 255)  #ffffff

    DARK_GREY = (30, 30, 30)
    YELLOW = (255, 255, 10)
    SOFT_YELLOW = (244, 208, 63)  #F4D03F
    LIGHT_YELLOW = (255, 255, 120)
    GREEN = (100, 255, 100)
    MODERN_GREEN = (46, 204, 113)  #2ECC71
    COOL_BLUE = (52, 152, 219)  #3498DB
    BLUE = (50, 200, 255)
    LIGHT_BLUE = (90, 200, 200)
    RED = (255, 140, 90)
    WARM_RED = (243, 11, 85)  #D35454
    ORANGE = (255, 100, 0)
    REDDISH_ORANGE = (230, 126, 34)  #E67E22
    BLACK = (0, 0, 0)
