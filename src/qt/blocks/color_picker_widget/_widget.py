from qtpy.QtCore import Signal
from qtpy.QtGui import QColor
from qtpy.QtWidgets import QWidget, QGridLayout

from smks_core.src.colors.data_formats import IntegerColor
from smks_core.src.logging import LOGGER
from smks_core.src.maya.enums import MayaColor
from smks_core.src.qt.blocks.color_picker_widget._color_button import (
    ColorButton)


class _ColorPickerWidget(QWidget):
    """Color Picking Dialog."""
    color_clicked = Signal(IntegerColor)

    def __init__(self, parent=None):
        """."""
        super().__init__(parent=parent)

        main_layout = QGridLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        max_row = 3
        enum_colors = list(MayaColor)
        LOGGER.info(f'enum_colors: {enum_colors}')
        max_col = len(enum_colors) / max_row
        colors = [_.value for _ in enum_colors]

        self.buttons = []
        for i, color in enumerate(colors):
            LOGGER.info(f'color: {color}')
            button = ColorButton(color, parent=self)
            LOGGER.info(f'button: {button}')

            button.setContentsMargins(0, 0, 0, 0)
            button.color_clicked.connect(self.color_clicked.emit)
            col = i / 3
            row = i % 3

            # Set Button Color
            q_color = QColor(*color)
            button.setStyleSheet('QPushButton {background-color: %s;}'
                                          % (q_color.name()))
            main_layout.addWidget(button, row, col)

        self.setLayout(main_layout)
