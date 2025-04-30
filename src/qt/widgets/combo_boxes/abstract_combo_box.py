from qtpy.QtWidgets import QComboBox


class AbstractComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.items = []

    def initialize(self, index=None):
        if not self.items:
            return None

        if index is None:
            index = 0
        self.setCurrentIndex(index)
        value = self.get()
        return value
