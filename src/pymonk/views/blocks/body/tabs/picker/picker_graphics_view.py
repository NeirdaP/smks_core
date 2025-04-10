from qtpy.QtWidgets import QGraphicsItem

from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items.limb_graph_nodes import \
    PycoeurLimbNode
from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.square_selection_graphics_view import \
    SquareSelectionGraphicsView


class PickerGraphicsView(SquareSelectionGraphicsView):
    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self.setMinimumSize(400, 400)

    @staticmethod
    def create_limb_node(parent: QGraphicsItem=None) -> PycoeurLimbNode:
        return PycoeurLimbNode(parent=parent)
