from qtpy.QtCore import Signal
from qtpy.QtWidgets import QPushButton
from qtpy.QtGui import QColor

from smks_core.src.colors.data_formats import Color


class ColorButton(QPushButton):
    color_clicked = Signal(Color)

    def __init__(self, color: Color, parent=None):
        super().__init__(parent=parent)
        self._color = color

        # Set Button Color
        q_color = QColor(*color.as_int_tuple())
        self.setStyleSheet(
            'QPushButton {background-color: %s;}' % (q_color.name()))

        self.clicked.connect(self._handle_color_clicked)

    @property
    def color(self) -> Color:
        return self._color

    def _handle_color_clicked(self):
        self.color_clicked.emit(self.color)
