from enum import Enum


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


class CssColor:
    BACKGROUND = 'transparent'
    OUTLINE = '#555'
    TEXT = 'white'

    BACKGROUND_HOVERED = 'rgba(255, 255, 255, 0.1)'
    BACKGROUND_CHECKED = '#9c9a35'
    OUTLINE_CHECKED = '#F4D03F'

    BACKGROUND_MARKED = '#35939c'
    OUTLINE_MARKED = '#40f5e3'
    TEXT_MARKED = '#40f5e3'

class CssBorderStyle:
    SOLID = 'solid'


class CssWidth:
    OUTLINE = 1
    OUTLINE_CHECKED = 2
    OUTLINE_MARKED = 2


class CssCorner:
    RADIUS = 8
