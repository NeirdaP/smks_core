from qtpy.QtWidgets import QDialog, QVBoxLayout, QListWidget


class SelectDialog(QDialog):
    def __init__(self, message, items, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._items = items

        main_layout = QVBoxLayout()

        self.list_widget = QListWidget(parent=self)
        self._item_names = [
            item.nodeName(stripNamespace=True) for item in self._items]
        self.list_widget.addItems(self._item_names)

        main_layout.addWidget(self.list_widget)

        self.setLayout(main_layout)

