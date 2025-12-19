from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QGridLayout

from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.enums import MayaColor
from smks_core.src.qt.blocks.color_picker_widget._color_button import (
    ColorButton)


class _ColorPickerWidget(QWidget):
    """Color Picking Dialog."""
    color_clicked = Signal(Color)

    def __init__(self, parent=None):
        """."""
        super().__init__(parent=parent)

        main_layout = QGridLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        max_row = 3
        for i, color in enumerate([_.value for _ in list(MayaColor)]):
            LOGGER.info(f'color: {color}')
            button = ColorButton(color, parent=self)
            LOGGER.info(f'button: {button}')

            button.setContentsMargins(0, 0, 0, 0)
            button.color_clicked.connect(self.color_clicked.emit)
            col = i / max_row
            row = i % max_row
            main_layout.addWidget(button, row, col)

        self.setLayout(main_layout)
