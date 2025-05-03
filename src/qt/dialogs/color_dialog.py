from qtpy.QtCore import Signal
from qtpy.QtWidgets import QDialog, QVBoxLayout, QCheckBox

from smks_core.src.colors.data_formats import IntegerColor
from smks_core.src.logging import LOGGER
from smks_core.src.qt.blocks.color_picker_widget import ColorPickerWidget


class ColorDialog(QDialog):
    """Color Picking Dialog."""
    color_clicked = Signal(IntegerColor)
    outliner_color_state_changed = Signal(bool)

    def __init__(self, parent=None):
        """."""
        super().__init__(parent=parent)
        self.setWindowTitle('Pick a Color')
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        picker_widget = ColorPickerWidget(parent=self)
        picker_widget.color_clicked.connect(self._handle_color_clicked)

        self.check_box = QCheckBox('Set Outliner color')
        self.check_box.stateChanged.connect(
                self.outliner_color_state_changed.emit)

        main_layout.addWidget(picker_widget)
        main_layout.addWidget(self.check_box)
        self.setLayout(main_layout)

    def set_outliner_color_state(self, state):
        self.check_box.setChecked(state)

    def _handle_color_clicked(self, color: IntegerColor):
        LOGGER.info(f'Handling color clicked: {color}')
        self.color_clicked.emit(color)
        self.accept()
