# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QCheckBox

# Core - Qt
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class MatrixConstraintView(QWidget):
    matrix_constraint_clicked = Signal()
    maintain_offset_state_changed = Signal(int)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        layout = QVBoxLayout()

        self.mo_check_box = QCheckBox('Maintain offset')
        self.mo_check_box.stateChanged.connect(
                self.maintain_offset_state_changed)

        button = SmartButton(icon='constraint', icon_color='yellow')
        button.clicked.connect(self.matrix_constraint_clicked)

        layout.addWidget(self.mo_check_box)
        layout.addWidget(button)

        self.setLayout(layout)
