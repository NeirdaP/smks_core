# Standard Libraries
from enum import Enum

# Qtpy
from qtpy.QtGui import QColor

# Core
from smks_core.src.smks_utils.colors import PrefColor


class PrefQColor(Enum):
    MAYA_WINDOW = QColor(*PrefColor.MAYA_WINDOW.value.as_int)
    MAYA_WINDOW_TEXT = QColor(*PrefColor.MAYA_WINDOW_TEXT.value.as_int)
    MAYA_BASE = QColor(*PrefColor.MAYA_BASE.value.as_int)
    MAYA_ALTERNATE_BASE = QColor(*PrefColor.MAYA_ALTERNATE_BASE.value.as_int)
    MAYA_TEXT = QColor(*PrefColor.MAYA_TEXT.value.as_int)
    MAYA_BUTTON = QColor(*PrefColor.MAYA_BUTTON.value.as_int)
    MAYA_BUTTON_TEXT = QColor(*PrefColor.MAYA_BUTTON_TEXT.value.as_int)
    MAYA_HIGHLIGHT = QColor(*PrefColor.MAYA_HIGHLIGHT.value.as_int)
    MAYA_HIGHLIGHTED_TEXT = QColor(
            *PrefColor.MAYA_HIGHLIGHTED_TEXT.value.as_int)

    DARK_GREY = QColor(*PrefColor.DARK_GREY.value.as_int)
    YELLOW = QColor(*PrefColor.YELLOW.value.as_int)
    SOFT_YELLOW = QColor(*PrefColor.SOFT_YELLOW.value.as_int)
    LIGHT_YELLOW = QColor(*PrefColor.LIGHT_YELLOW.value.as_int)
    GREEN = QColor(*PrefColor.GREEN.value.as_int)
    MODERN_GREEN = QColor(*PrefColor.MODERN_GREEN.value.as_int)
    COOL_BLUE = QColor(*PrefColor.COOL_BLUE.value.as_int)
    BLUE = QColor(*PrefColor.BLUE.value.as_int)
    LIGHT_BLUE = QColor(*PrefColor.LIGHT_BLUE.value.as_int)
    PINK = QColor(*PrefColor.PINK.value.as_int)
    RED = QColor(*PrefColor.RED.value.as_int)
    ORANGE_RED = QColor(*PrefColor.ORANGE_RED.value.as_int)
    WARM_RED = QColor(*PrefColor.WARM_RED.value.as_int)
    ORANGE = QColor(*PrefColor.ORANGE.value.as_int)
    LIGHT_ORANGE = QColor(*PrefColor.LIGHT_ORANGE.value.as_int)
    REDDISH_ORANGE = QColor(*PrefColor.REDDISH_ORANGE.value.as_int)
    BLACK = QColor(*PrefColor.BLACK.value.as_int)
    WHITE = QColor(*PrefColor.WHITE.value.as_int)