from qtpy.QtWidgets import QGraphicsItem
from qtpy.QtCore import Qt

from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items._abstract_graph_node_sub_part import \
    _AbstractGraphNodeSubPart


class BadgeGraphNode(_AbstractGraphNodeSubPart):
    _default_color = Qt.green
    _brush = Qt.NoBrush

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setAcceptedMouseButtons(Qt.NoButton)
        self.setFlag(QGraphicsItem.ItemIsSelectable, False)
        self.setFlag(QGraphicsItem.ItemIsFocusable, False)

    def paint(self, painter, option, widget):
        """
        """
        super().paint(painter, option, widget)

        # Paint Main Shape ----------------------------------------------------
        painter.drawRoundedRect(self.boundingRect(),
                                *self.corner_radii)

        # Paint Text Label ----------------------------------------------------
        painter.drawText(self.label_rect, self.label, self.text_option)


class FkBadge(BadgeGraphNode):
    _color = Qt.blue


class IkBadge(BadgeGraphNode):
    _color = Qt.cyan


class BendBadge(BadgeGraphNode):
    _color = Qt.cyan


class BendExtremeBadge(BadgeGraphNode):
    _color = Qt.cyan


class MicroBadge(BadgeGraphNode):
    _color = Qt.darkCyan


class RibbonBadge(BadgeGraphNode):
    _color = Qt.darkCyan


class IkSplineBadge(BadgeGraphNode):
    _color = Qt.darkCyan
