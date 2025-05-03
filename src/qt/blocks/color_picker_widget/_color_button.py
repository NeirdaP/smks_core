from qtpy.QtCore import Signal
from qtpy.QtWidgets import QPushButton

from smks_core.src.colors.data_formats import IntegerColor


class ColorButton(QPushButton):
    color_clicked = Signal(IntegerColor)

    def __init__(self, color: IntegerColor, parent=None):
        super().__init__(parent=parent)
        self._color = color
        self.clicked.connect(self._handle_color_clicked)

    @property
    def color(self) -> IntegerColor:
        return self._color

    def _handle_color_clicked(self):
        self.color_clicked.emit(self.color)
