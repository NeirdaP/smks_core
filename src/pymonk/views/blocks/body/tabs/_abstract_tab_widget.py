from qtpy.QtWidgets import QWidget, QVBoxLayout


class AbstractTabWidget(QWidget):
    tab_label = 'Abstract'

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.graph = None
        self.buttons_widget = None

        self.setLayout(QVBoxLayout())
