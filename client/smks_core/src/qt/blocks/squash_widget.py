"""Squash Ui Module."""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from smks_core.src.pymel.core.nodes.selection import get_selected_transforms
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SquashWidget(QWidget):
    """Create Squash."""
    add_squash_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        # Qt ------------------------------------------------------------------
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(0, 0, 0, 0)

        add_squash_button = SmartButton(icon=SmartIcon('squash'))
        add_squash_button.clicked.connect(self.add_squash_clicked.emit)

        h_layout.addWidget(add_squash_button)
        self.layout().addLayout(h_layout)

    @property
    def selected_transforms(self):
        selected_transforms = get_selected_transforms()
        if not selected_transforms:
            raise RuntimeError('Please select transforms first.')
        return selected_transforms
