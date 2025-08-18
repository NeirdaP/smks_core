from qtpy.QtWidgets import QDialog

from smks_core.src.qt.blocks.resize_controller_layout import (
    ResizeControllerLayout)


class ResizeDialog(QDialog):
    """Controller Resize."""

    def __init__(self, parent=None):
        """."""
        # super(ResizeDialog, self).__init__(
        #     parent=parent,
        #     f=QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.WindowCloseButtonHint)
        super().__init__(parent=parent)
        self.setWindowTitle("Resize shapes")
        self.setModal(False)
        self.setLayout(ResizeControllerLayout())
