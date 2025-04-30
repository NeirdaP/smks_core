from qtpy.QtWidgets import QComboBox


class AssetComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

        # re-enable to enter the text, but looses the ability to open from text.
        # self.setEditable(True)
        # self.lineEdit().setReadOnly(True)
        # self.lineEdit().setEnabled(False)
        # self.lineEdit().setAlignment(Qt.AlignCenter)

        self.setStyleSheet("font-size: 12pt; font-weight: bold; color: lime")

    def showPopup(self):
        # Override the showPopup method to open the menu when the text field is
        # clicked
        index = self.model().index(self.currentIndex(), 0)  # Get QModelIndex
        self.view().setCurrentIndex(index)
        super().showPopup()
