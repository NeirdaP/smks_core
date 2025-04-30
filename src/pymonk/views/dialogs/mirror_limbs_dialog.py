
from qtpy.QtWidgets import QLabel, QCheckBox

from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog


class MirrorLimbsDialog(ConfirmDialog):
    """Confirm Dialog."""

    def __init__(self, message=None, center=False, parent=None):
        """Constructor."""
        super().__init__(message, center=center, parent=parent)

        self.layout().addWidget(QLabel('Mirror Direction'))
        self.custom_shapes_check_box = QCheckBox('Custom Shapes')
        self.layout().addWidget(self.custom_shapes_check_box)
