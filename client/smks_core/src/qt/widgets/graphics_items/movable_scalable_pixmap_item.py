# Qtpy
from qtpy.QtWidgets import QGraphicsPixmapItem

# Core - Qt
from smks_core.src.qt.widgets.graphics_items.movable_pixmap_item import (
    MovablePixmapItem)


class MovableScalablePixmapItem(MovablePixmapItem):
    def __init__(self, pixmap):
        super().__init__(pixmap)
        self.setFlag(QGraphicsPixmapItem.ItemIsMovable)
        self.setFlag(QGraphicsPixmapItem.ItemIsSelectable)
        self.setFlag(QGraphicsPixmapItem.ItemSendsGeometryChanges)

        # Store the original size for scaling calculations
        self.original_size = self.boundingRect().size()

    # Override itemChange to handle scaling and resizing
    def itemChange(self, change, value):
        if change == QGraphicsPixmapItem.ItemScaleChange and self.isSelected():
            return value * 1.01  # Increase scale by 1% when selected

        if change == QGraphicsPixmapItem.ItemPositionChange and self.isSelected():
            # Calculate the new size based on the position change
            new_size = self.original_size * self.scale()
            self.prepareGeometryChange()  # Notify the scene of the change
            # self.setRect(self.sceneBoundingRect().x(),
            #              self.sceneBoundingRect().y(),
            #              new_size.width(), new_size.height())

        return super().itemChange(change, value)
