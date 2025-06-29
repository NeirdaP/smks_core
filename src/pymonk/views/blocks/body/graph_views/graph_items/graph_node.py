from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtCore import QPointF, Qt, QObject, Signal
from qtpy.QtGui import QPen, QTextOption
from smks_core.src.pymonk.core.graph_settings.utils import (
    get_dimensions_from_units, get_label_dimensions,
    get_position_from_dimensions, get_splits)

from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    _abstract_graph_node import SmartGraphicsItem
from smks_core.src.python.maths.vectors.data_formats import Vector2


class GraphNode(SmartGraphicsItem):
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
        super().__init__(parent=parent)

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


def set_node_shape(node: GraphNode, unit, units, margin, corner_radius,
                   outline_style):
    node.set_pen_style(outline_style)
    dimensions = get_dimensions_from_units(unit, units)
    label_dimensions = get_label_dimensions(dimensions, margin)
    shape_position = get_position_from_dimensions(dimensions)
    label_position = get_position_from_dimensions(label_dimensions)
    node.set_corner_radius(corner_radius)
    node.set_shape_rect(*shape_position, *dimensions)
    node.set_margin(margin)
    node.set_label_rect(*label_position, *label_dimensions)
    node.set_splits(get_splits(unit, units, dimensions))
