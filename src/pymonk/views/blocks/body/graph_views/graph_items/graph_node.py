from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtCore import QPointF, Qt, QObject, Signal
from qtpy.QtGui import QPen, QTextOption

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    _abstract_graph_node import SmartGraphicsItem
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.utils import \
    _get_snapped_position
from smks_core.src.python.maths.vectors.data_formats import Vector2


class GraphNode(QObject, SmartGraphicsItem):
    """
    Class that represents a common QGraphicsItem node that should be uses in
    Pymonk QGraphicsScenes.
    Extended AbstractGraphNode that has a direction and variable width a height
        based on its attributes' value.
        for each attribute in add_fk, add_ik, add_ribbon, add_ik_spline
    Methods:
        - set_direction: to specify node's new graph direction (either x or y).
        - set_segments: specify the amount of segments the nod should display,
        affecting its width and height, based its direction.
    """
    Type = SmartGraphicsItem.Type + 1

    position_changed = Signal(QObject, Vector2)

    def __init__(self, parent=None):
        QObject.__init__(self, parent=parent)
        SmartGraphicsItem.__init__(self, parent=parent)

    # region Properties
    @property
    def text_option(self):
        text_option = QTextOption()
        # text_option.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        text_option.setAlignment(Qt.AlignBottom | Qt.AlignLeft)

        text_option.setWrapMode(QTextOption.WrapAnywhere)
        return text_option
    # endregion

    # region Public Methods
    def type(self):
        return GraphNode.Type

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
        if change == QGraphicsItem.ItemPositionChange:
            _get_snapped_position(value)

        if change == QGraphicsItem.ItemPositionHasChanged:
            self.update_edges()

            # # store position change
            # position = (value.x(), value.y())
            # node_size = (self.boundingRect().width(),
            #              self.boundingRect().height())

            self.position_changed.emit(self, Vector2(value.x(), value.y()))

        return super().itemChange(change, value)

    def paint(self, painter, option, widget):
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(self.shape_rect, *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)

        # Paint Split Lines ---------------------------------------------------
        splits = self.splits
        if not splits:
            return
        # Draw split lines across the node to represent the limb's segments.
        splits_line_color = self.outline_q_color
        splits_line_color.setAlpha(128)

        for p1, p2 in splits:
            painter.setPen(QPen(splits_line_color, 0))
            painter.drawLine(QPointF(*p1), QPointF(*p2))
    # endregion

    # region Private Methods

