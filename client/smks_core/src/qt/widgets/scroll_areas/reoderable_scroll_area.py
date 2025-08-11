from qtpy.QtWidgets import QScrollArea, QWidget, QVBoxLayout, QSizePolicy

from smks_core.src.qt.widgets.labels.draggable_label import DraggableLabel


# from smks_core.src.qt import DraggableLabel


class ReorderableScrollArea(QScrollArea):
    """
    A scrollable area that allows reordering of items.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        # Create main container widget and layout
        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)
        self.container.setLayout(self.layout)

        # Set the container as the widget for the scroll area
        self.setWidget(self.container)
        self.setWidgetResizable(True)

        # Optional: Set scroll area size policy for responsiveness
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        self.setMaximumWidth(200)  # Set a max width if desired

    def add_item(self, text):
        # Create a label or any widget to represent the item
        item = DraggableLabel(text)
        self.layout.addWidget(item)

    def clear(self):
        """
        Clears all items in the scroll area's layout.
        """
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def on_item_moved(self):
        # Called after items are reordered
        print("Item order has changed")
