from qtpy.QtCore import Qt
from qtpy.QtWidgets import QProgressDialog


class ProgressDialog(QProgressDialog):
    def __init__(self, label_text, parent=None):
        super().__init__(parent=parent)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setLabelText(label_text)
        self.setCancelButton(None)

        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.show()
