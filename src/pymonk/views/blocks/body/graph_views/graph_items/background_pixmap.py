from qtpy.QtWidgets import QGraphicsPixmapItem

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.widgets.graphics_items.movable_scalable_pixmap_item import MovableScalablePixmapItem


class BackgroundGraphicsPixmapItem(MovableScalablePixmapItem):
    def itemChange(self, change, value):
        """
        Subclassing of built function that watches any change on Graph items.
        If an item position change occurs, update the edges linking the nodes
        together.
        Args:
            change: type of change
            value:

        Returns:
            inherited return value from mother class.itemChange method
        """
        if change == QGraphicsPixmapItem.ItemPositionChange:
            # self.update_edges()

            # store position change
            position = (value.x(), value.y())
            node_size = (self.boundingRect().width(),
                         self.boundingRect().height())

            # LOGGER.info(f'itemChange: {change} (value: {value})')
            if self.position_callback:
                LOGGER.warning('Please implement signal for this')
                # Deprecated
                # self.controller.add_position_to_update(self, position)
                try:
                    LOGGER.warning('Please implement signal for this')
                    # self.position_callback()  # deprecated
                    # self.model.add_size_to_update(self, node_size)
                    # self.controller.set_pymel_graph_size()

                except RuntimeError as e:
                    LOGGER.error(str(e))
                    pass
        return super().itemChange(change, value)

    def mouseDoubleClickEvent(self, event):
        self.controller.set_background_scale(self)
