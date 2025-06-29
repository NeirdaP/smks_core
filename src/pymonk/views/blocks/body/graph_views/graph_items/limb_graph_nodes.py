from qtpy.QtWidgets import QGraphicsObject

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_node\
    import GraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.utils\
    import _get_snapped_position
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.python.object_types import check_type


class LimbNode(GraphNode):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

    def set_position(self, position: Vector2):
        """
        Place the given node at given position and update its edges
        Args:
            position: x, y position
        """
        LOGGER.info(f'setting {self} position..')
        LOGGER.info(f'    position: {position}')
        check_type(position, Vector2, 'position')
        self.setPos(*position)
        LOGGER.info(f'    updating edges...')
        self.update_edges()
        LOGGER.info(f'    Done setting {self} position at: {position}')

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
        if change == QGraphicsObject.ItemPositionChange:
            _get_snapped_position(value)

        if change == QGraphicsObject.ItemPositionHasChanged:
            self.update_edges()

            self.position_changed.emit(self, Vector2(value.x(), value.y()))

        return super().itemChange(change, value)

    # def mouseDoubleClickEvent(self, event):
    #     self.controller.set_limb_model_attributes(self)
        
    # def paint(self, painter, option, widget):
    #     super().paint(painter, option, widget)


class PycoeurLimbNode(LimbNode):
    _alpha = 0

    @property
    def alpha(self):
        return self._alpha

    def mouseDoubleClickEvent(self, event):
        # QGraphicsItem.mouseDoubleClickEvent(event)
        LOGGER.info('doing nothing')
        pass
