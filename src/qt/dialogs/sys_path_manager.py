import sys

from qtpy.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QListWidget,
                            QAbstractItemView, QListWidgetItem)

from smks_core.src.logging.singletons import LOGGER


class SysPathManagerUi(QWidget):
    def __init__(self):
        super().__init__()

        # Layout
        layout = QVBoxLayout()
        self.setWindowTitle('sys.path manager')
        self.setLayout(layout)

        # Update Button
        update_button = QPushButton('Refresh...')
        update_button.setStyleSheet(
            "QPushButton { background-color: green; color : black }")
        update_button.clicked.connect(self.update_button_clicked)
        layout.addWidget(update_button)

        # List Widget
        self.list_widget = QListWidget()
        self.list_widget.setSelectionMode(QAbstractItemView.MultiSelection)
        layout.addWidget(self.list_widget)

        # Remove Button
        remove_button = QPushButton('Remove selected from sys.path...')
        remove_button.setStyleSheet(
            "QPushButton { background-color: red; color : black }")
        remove_button.clicked.connect(self.remove_button_clicked)
        layout.addWidget(remove_button)

        self.initialize()

    def _update_list_widget(self):
        self.list_widget.clear()
        paths = sys.path
        for path in paths:
            list_widget_item = QListWidgetItem(path)
            self.list_widget.addItem(list_widget_item)

        return self.list_widget

    def update_button_clicked(self):
        self._update_list_widget()

    def remove_button_clicked(self):
        logger = LOGGER.getLogger('maya_tools.py_tools')
        selected_items = self.list_widget.selectedItems()
        if not selected_items:
            logger.warning('No path to remove was selected.')
            return False

        removed_paths = []
        for item in selected_items:
            path = item.text()
            if path in sys.path:
                removed_paths.append(path)
                sys.path.remove(path)
            else:
                LOGGER.warning('This path is not in sys.path.')

        self._update_list_widget()

    def initialize(self):
        self._update_list_widget()

    def run(self):
        self.show()
