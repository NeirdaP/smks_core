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
    MAYA_WINDOW = QColor(*PrefColor.MAYA_WINDOW.value)
    MAYA_WINDOW_TEXT = QColor(*PrefColor.MAYA_WINDOW_TEXT.value)
    MAYA_BASE = QColor(*PrefColor.MAYA_BASE.value)
    MAYA_ALTERNATE_BASE = QColor(*PrefColor.MAYA_ALTERNATE_BASE.value)
    MAYA_TEXT = QColor(*PrefColor.MAYA_TEXT.value)
    MAYA_BUTTON = QColor(*PrefColor.MAYA_BUTTON.value)
    MAYA_BUTTON_TEXT = QColor(*PrefColor.MAYA_BUTTON_TEXT.value)
    MAYA_HIGHLIGHT = QColor(*PrefColor.MAYA_HIGHLIGHT.value)
    MAYA_HIGHLIGHTED_TEXT = QColor(*PrefColor.MAYA_HIGHLIGHTED_TEXT.value)


    DARK_GREY = QColor(*PrefColor.DARK_GREY.value)
    YELLOW = QColor(*PrefColor.YELLOW.value)
    LIGHT_YELLOW = QColor(*PrefColor.LIGHT_YELLOW.value)
    GREEN = QColor(*PrefColor.GREEN.value)
    BLUE = QColor(*PrefColor.BLUE.value)
    LIGHT_BLUE = QColor(*PrefColor.LIGHT_BLUE.value)
    RED = QColor(*PrefColor.RED.value)
    ORANGE = QColor(*PrefColor.ORANGE.value)


class NiceQColor:
    # Custom UI-friendly color palette
    YELLOW = QColor(*PrefColor.SOFT_YELLOW.value)
    BLUE = QColor(*PrefColor.COOL_BLUE.value)
    GREEN = QColor(*PrefColor.MODERN_GREEN.value)
    RED = QColor(*PrefColor.WARM_RED.value)
    ORANGE = QColor(*PrefColor.REDDISH_ORANGE.value)


class HexaColor:
    RED = '#cbb0de'
    ORANGE = '#cbb0de'
    YELLOW = '#f4be04'
    GREEN = '#91ba60'
    BLACK = '#000000'
    GREY = '#cbb0de'
