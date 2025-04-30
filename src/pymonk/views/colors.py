from enum import Enum

from qtpy.QtGui import QColor


class PymonkColors(Enum):
    YELLOW = QColor(252, 255, 144)
    RED = QColor(242, 117, 79)
    BLUE = QColor(0, 255, 255)
    GREEN = QColor(0, 230, 100)
    GREY = QColor(178, 178, 178)
    ORANGE = QColor(255, 154, 0)


class UiColors(Enum):
    HIGHLIGHT = PymonkColors.BLUE.value
    DISABLED = PymonkColors.GREY.value
