from qtpy.QtCore import Signal
from qtpy.QtWidgets import QPushButton

from smks_core.src.colors.data_formats import Color


class ColorButton(QPushButton):
    color_clicked = Signal(Color)

    def __init__(self, color: Color, parent=None):
        super().__init__(parent=parent)
        self._color = color
        self.clicked.connect(self._handle_color_clicked)

    @property
    def color(self) -> Color:
        return self._color

    def _handle_color_clicked(self):
        self.color_clicked.emit(self.color)
