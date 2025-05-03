from enum import Enum

from smks_core.src.colors.data_formats import IntegerColor


class MayaArgs:
    EDIT = 'edit'
    QUERY = 'query'


class MayaSide:
    CENTER = 'Center'
    LEFT = 'Left'
    RIGHT = 'Right'
    NONE = 'None'


class MayaColorName(Enum):
    GREY = "grey"
    BLACK = "black"
    DARK_GREY = "dark grey"
    LIGHT_GREY = "light grey"
    DARK_RED = "dark red"
    DARK_BLUE = "dark blue"
    BLUE = "blue"
    DARK_GREEN = "dark green"
    DARK_PURPLE = "dark purple"
    FUCHSIA = "fuchsia"
    BROWN = "brown"
    DARK_BROWN = "dark brown"
    BROWN_RED = "brown red"
    RED = "red"
    GREEN = "green"
    FADE_BLUE = "fade blue"
    WHITE = "white"
    YELLOW = "yellow"
    LIGHT_BLUE = "light blue"
    LIGHT_GREEN = "light green"
    PINK = "pink"
    ORANGE = "orange"
    LIGHT_YELLOW = "light yellow"
    FADE_GREEN = "fade green"
    LIGHT_BROWN = "light brown"
    KHAKI = "khaki"
    GRASS_GREEN = "grass green"
    BLUE_GREEN = "blue green"
    TURQUOISE = "turquoise"
    LIGHT_FADE_BLUE = "light fade blue"
    PURPLE = "purple"
    MAUVE = "mauve"


class MayaColor(Enum):
    GREY = IntegerColor(0.50, 0.50, 0.50)
    BLACK = IntegerColor(0.00, 0.00, 0.00)
    DARK_GREY = IntegerColor(0.25, 0.25, 0.25)
    LIGHT_GREY = IntegerColor(0.50, 0.50, 0.50)
    DARK_RED = IntegerColor(0.61, 0.00, 0.16)
    DARK_BLUE = IntegerColor(0.00, 0.02, 0.38)
    BLUE = IntegerColor(0.00, 0.00, 1.00)
    DARK_GREEN = IntegerColor(0.00, 0.27, 0.10)
    DARK_PURPLE = IntegerColor(0.15, 0.00, 0.26)
    FUCHSIA = IntegerColor(0.78, 0.00, 0.78)
    BROWN = IntegerColor(0.54, 0.28, 0.20)
    DARK_BROWN = IntegerColor(0.25, 0.14, 0.12)
    BROWN_RED = IntegerColor(0.60, 0.15, 0.00)
    RED = IntegerColor(1.00, 0.00, 0.00)
    GREEN = IntegerColor(0.00, 1.00, 0.00)
    FADE_BLUE = IntegerColor(0.00, 0.25, 0.60)
    WHITE = IntegerColor(1.00, 1.00, 1.00)
    YELLOW = IntegerColor(1.00, 1.00, 0.00)
    LIGHT_BLUE = IntegerColor(0.39, 0.86, 1.00)
    LIGHT_GREEN = IntegerColor(0.26, 1.00, 0.64)
    PINK = IntegerColor(1.00, 0.69, 0.69)
    ORANGE = IntegerColor(0.89, 0.67, 0.47)
    LIGHT_YELLOW = IntegerColor(1.00, 1.00, 0.39)
    FADE_GREEN = IntegerColor(0.00, 0.60, 0.33)
    LIGHT_BROWN = IntegerColor(0.63, 0.42, 0.19)
    KHAKI = IntegerColor(0.62, 0.63, 0.19)
    GRASS_GREEN = IntegerColor(0.41, 0.63, 0.19)
    BLUE_GREEN = IntegerColor(0.19, 0.63, 0.36)
    TURQUOISE = IntegerColor(0.19, 0.63, 0.63)
    LIGHT_FADE_BLUE = IntegerColor(0.19, 0.40, 0.63)
    PURPLE = IntegerColor(0.43, 0.19, 0.63)
    MAUVE = IntegerColor(0.63, 0.19, 0.42)
