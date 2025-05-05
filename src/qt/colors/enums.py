from enum import Enum

from qtpy.QtCore import Qt
from qtpy.QtGui import QColor

from smks_core.src.colors.enums import PrefColor


class BaseQColor:
    BLACK = QColor(Qt.black)
    GRAY = QColor(Qt.gray)
    WHITE = QColor(Qt.white)
    BLUE = QColor(Qt.blue)
    GREEN = QColor(Qt.green)
    DARK_GREEN = QColor(Qt.darkGreen)
    YELLOW = QColor(Qt.yellow)
    DARK_YELLOW = QColor(Qt.darkYellow)
    RED = QColor(Qt.red)
    DARK_RED = QColor('darkred')
    ORANGE = QColor('orange')
    LIME = QColor('lime')


class LogQColor(Enum):
    DEBUG = BaseQColor.GRAY
    INFO = BaseQColor.LIME
    WARNING = BaseQColor.YELLOW
    ERROR = BaseQColor.ORANGE
    CRITICAL = BaseQColor.DARK_RED
    DEFAULT = BaseQColor.BLACK

    @classmethod
    def from_level(cls, level: str) -> QColor:
        """
        Return the QColor associated with the given level, or DEFAULT if the
        level is invalid.
        """
        try:
            return cls[level].value
        except KeyError:
            return cls.DEFAULT.value


class StyleColor:
    MAYA_WINDOW = QColor(*PrefColor.MAYA_WINDOW.value.as_int_tuple())
    MAYA_WINDOW_TEXT = QColor(*PrefColor.MAYA_WINDOW_TEXT.value.as_int_tuple())
    MAYA_BASE = QColor(*PrefColor.MAYA_BASE.value.as_int_tuple())
    MAYA_ALTERNATE_BASE = QColor(
            *PrefColor.MAYA_ALTERNATE_BASE.value.as_int_tuple())
    MAYA_TEXT = QColor(*PrefColor.MAYA_TEXT.value.as_int_tuple())
    MAYA_BUTTON = QColor(*PrefColor.MAYA_BUTTON.value.as_int_tuple())
    MAYA_BUTTON_TEXT = QColor(*PrefColor.MAYA_BUTTON_TEXT.value.as_int_tuple())
    MAYA_HIGHLIGHT = QColor(*PrefColor.MAYA_HIGHLIGHT.value.as_int_tuple())
    MAYA_HIGHLIGHTED_TEXT = QColor(
            *PrefColor.MAYA_HIGHLIGHTED_TEXT.value.as_int_tuple())


    DARK_GREY = QColor(*PrefColor.DARK_GREY.value.as_int_tuple())
    YELLOW = QColor(*PrefColor.YELLOW.value.as_int_tuple())
    LIGHT_YELLOW = QColor(*PrefColor.LIGHT_YELLOW.value.as_int_tuple())
    GREEN = QColor(*PrefColor.GREEN.value.as_int_tuple())
    BLUE = QColor(*PrefColor.BLUE.value.as_int_tuple())
    LIGHT_BLUE = QColor(*PrefColor.LIGHT_BLUE.value.as_int_tuple())
    RED = QColor(*PrefColor.RED.value.as_int_tuple())
    ORANGE = QColor(*PrefColor.ORANGE.value.as_int_tuple())


class NiceQColor:
    # Custom UI-friendly color palette
    YELLOW = QColor(*PrefColor.SOFT_YELLOW.value.as_int_tuple())
    BLUE = QColor(*PrefColor.COOL_BLUE.value.as_int_tuple())
    GREEN = QColor(*PrefColor.MODERN_GREEN.value.as_int_tuple())
    RED = QColor(*PrefColor.WARM_RED.value.as_int_tuple())
    ORANGE = QColor(*PrefColor.REDDISH_ORANGE.value.as_int_tuple())


class HexaColor:
    RED = '#cbb0de'
    ORANGE = '#cbb0de'
    YELLOW = '#f4be04'
    GREEN = '#91ba60'
    BLACK = '#000000'
    GREY = '#cbb0de'
