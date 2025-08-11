# Qtpy
from qtpy.QtCore import Qt
from qtpy.QtWidgets import QGraphicsPixmapItem

# Core - Qt
from smks_core.src.qt.widgets.graphics_items.sortable_graphics_pixmap_item\
    import SortableGraphicsPixmapItem


class MovablePixmapItem(SortableGraphicsPixmapItem):
    def __init__(self, pixmap):
        super().__init__(pixmap)
        self.setFlag(QGraphicsPixmapItem.ItemIsMovable)

    # Override the mousePressEvent to customize behavior
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setFlag(QGraphicsPixmapItem.ItemIsMovable,
                         True)  # Disable moving temporarily
            super().mousePressEvent(event)

    # Override the mouseReleaseEvent to reset behavior
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setFlag(QGraphicsPixmapItem.ItemIsMovable,
                         False)  # Enable moving
            super().mouseReleaseEvent(event)
