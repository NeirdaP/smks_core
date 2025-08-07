from qtpy.QtCore import Qt
from qtpy.QtWidgets import QListWidget, QSizePolicy

from smks_core.src.logging.singletons import LOGGER


class ReorderableListWidget(QListWidget):
    """
    Handles drop event
    """
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDefaultDropAction(Qt.MoveAction)
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        # self.setMaximumWidth(100)
        # self.setEnabled(False)

    def on_item_moved(self):
        # Called after items are reordered
        LOGGER.info(f'Item order has changed: {self.get_builders()}')

    def dropEvent(self, event):
        super().dropEvent(event)  # Call the base dropEvent to handle the reordering
        # Emit a custom signal or call a method after reordering
        self.on_item_moved()  # Call the on_item_moved method of the MainWindow
