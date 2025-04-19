from typing import Type

from qtpy.QtGui import QPen, QColor, QPixmap
from qtpy.QtCore import Signal, QPoint, QObject
from qtpy.QtWidgets import QGraphicsScene, QGraphicsLineItem

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.views.blocks.body.graph_views.pymonk_icon import (
    PymonkIcon)
from smks_core.src.python.maths.vectors.data_formats import (Vector2)
from smks_core.src.colors.data_formats import IntegerColor
from smks_core.src.python.object_types import check_type
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    background_pixmap import BackgroundGraphicsPixmapItem
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    badge_graph_nodes import BadgeGraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_edge\
    import Edge
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_node\
    import GraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    limb_graph_nodes import LimbNode


class AssetGraphicsScene(QGraphicsScene):
    """
    QGraphicsScene subclass that provides methods to draw:
    - background
    - lines
    - limb_nodes
    - badges (inside a limb node)
    - edges (to connect limb nodes together and represent hierarchy)
    """
    selection_changed = Signal(list)
    item_position_changed = Signal(QObject, Vector2)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.selectionChanged.connect(self._handle_selection_changed)

    # region Public Methods
    def draw_line(self, p1: Vector2, p2: Vector2, color: IntegerColor):
        line = QGraphicsLineItem(p1.x, p1.y, p2.x, p2.y)
        line.setPen(QPen(QColor(*color)))
        self.addItem(line)
        return line

    def draw_limb(self, parent: LimbNode = None,
                  read_only: bool=True) -> LimbNode:
        # Create
        node = LimbNode(parent=parent)
        node.position_changed.connect(self.item_position_changed.emit)

        # node = QGraphicsRectItem(parent=parent)
        self.addItem(node)

        if not read_only:
            LOGGER.warning('To Fix later: node position changed signal')
            # TODO - FIX  # node.position_changed.connect(
            #         self.handle_node_position_changed)
            # node.position_changed.connect(self.node_position_changed.emit)
            # node.set_position_callback(self.controller.store_graph_position)
            # self.node_added.emit(node, limb.model)
            # TODO - FIX
        return node

    def draw_badge(self, badge_type: Type[BadgeGraphNode],
                   parent: GraphNode=None) -> BadgeGraphNode:
        """
        Cast a badge instance of given badge_class type, with given label, and
        point coordinates, with optional parent
        Args:
            badge_type: BadgeGraphNode type.
            parent: optional parent node.

        Returns:
            New badge instance of specified type
        """
        badge = badge_type(parent=parent)
        self.addItem(badge)
        return badge

    def draw_background(self, path: str, pos: QPoint,
                        scale: float) -> BackgroundGraphicsPixmapItem:
        """
        Draw a background image in the QGraphicsScene of the QGraphicsView.
        Args:
            path: Path to the background image.
            pos:
            scale:

        Returns:

        """
        check_type(path, str, 'path')
        check_type(pos, QPoint, 'pos')
        check_type(scale, float, 'scale')

        image = QPixmap(path)
        pixmap_item = BackgroundGraphicsPixmapItem(image)
        pixmap_item.setPos(pos)
        pixmap_item.setScale(scale)

        if not self.read_only:
            LOGGER.warning(
                'Please Implement pixmap position setting.')
            # pixmap_item.set_position_callback(
            #     self.controller.store_graph_position)
        # pixmap_item.setZValue(-1)  # Move to the back

        self.addItem(pixmap_item)
        # scene.setSceneRect(image.rect())
        return pixmap_item

    @staticmethod
    def draw_edge(parent, child, color: QColor, outline_color: QColor) -> Edge:
        edge = Edge(parent, child, color, outline_color)
        parent_z_value = child.zValue()
        edge.setZValue(-1)
        return edge

    def set_edges_display(self, state):
        edges = self.edges
        for edge in edges:
            edge.setVisible(state)

    def draw_relationship(self, parent: GraphNode, child: GraphNode,
                          color: QColor, outline_color=QColor):
        return self.draw_edge(parent, child, color, outline_color)
    # endregion

    # region Private Methods
    def _handle_selection_changed(self):
        LOGGER.info(f'selection changed: {self.selectedItems()}')
        self.selection_changed.emit(self.selectedItems())

    def _draw_icon(self):
        """Deprecated"""
        self.addItem(PymonkIcon())
    # endregion
