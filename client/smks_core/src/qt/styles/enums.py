from enum import Enum

from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.colors import PrefColor


class AlignType(Enum):
    LEFT = 'AlignLeft'
    CENTER = 'AlignCenter'
    RIGHT = 'AlignRight'


class CssProperty(Enum):
    COLOR = 'color'
    BACKGROUND_COLOR = 'background-color'
    PADDING = 'padding'
    BORDER = 'border'
    BORDER_RADIUS = 'border-radius'


class CssPseudoClass:
    HOVER = ':hover'
    PRESSED = ':pressed'
    CHECKED= ':checked'
    DISABLED = ':disabled'
    FOCUS = ':focus'


class CssColorStyle:
    BACKGROUND = PrefColor.MAYA_BUTTON.value  # Color(0, 0, 0, 0)
    OUTLINE = PrefColor.LIGHT_GREY.value  # Color(85, 85, 85)  #555
    TEXT =  Color(255, 255, 255)  #ffffff

    # BACKGROUND_HOVERED = 'rgba(255, 255, 255, 0.1)'
    BACKGROUND_HOVERED = Color(255, 255, 255, 0.1)
    BACKGROUND_CHECKED = Color(156, 154, 53)  #9c9a35
    OUTLINE_CHECKED = Color(244, 208, 63)  #F4D03F

    BACKGROUND_MARKED = Color(53, 147, 156)   #35939c
    OUTLINE_MARKED = Color(64, 245, 227)  #40f5e3
    TEXT_MARKED = Color(64, 245, 227)  #40f5e3

class CssBorderStyle:
    SOLID = 'solid'


class CssWidth:
    OUTLINE = 1
    OUTLINE_CHECKED = 2
    OUTLINE_MARKED = 2


class CssCorner:
    RADIUS = 8
