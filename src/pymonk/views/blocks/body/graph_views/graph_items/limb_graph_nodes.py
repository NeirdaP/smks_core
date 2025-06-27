from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_node import \
    GraphNode


class LimbNode(GraphNode):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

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
