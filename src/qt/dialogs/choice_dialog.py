from qtpy.QtWidgets import QDialog, QVBoxLayout, QListWidget


class ChoiceDialog(QDialog):
    def __init__(self, message, items, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self.setLayout(QVBoxLayout())
        self.list_widget = QListWidget()
        self._items = items
        self._item_names = [
            item.nodeName(stripNamespace=True) for item in self._items]
        self.list_widget.addItems(self._item_names)
        self.layout().addWidget(self.list_widget)
