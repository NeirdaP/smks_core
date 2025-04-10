import weakref
import math

from qtpy.QtCore import Qt, QPointF, QLineF, QRectF, QSizeF
from qtpy.QtGui import QPen, QPolygonF, QColor
from qtpy.QtWidgets import QGraphicsItem

from smks_core.src.python.maths.constants import PI
from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items.graph_node import GraphNode


class Edge(QGraphicsItem):
    Type = QGraphicsItem.UserType + 2

    def __init__(self,
                 source: GraphNode,
                 destination: GraphNode,
                 color: QColor,
                 outline_color: QColor):
        """

        Args:
            source:
            destination:
            color:
        """
        super().__init__(parent=destination)

        self.source = weakref.ref(source)
        self.destination = weakref.ref(destination)
        self._color = color
        self._outline_color = outline_color

        self.arrowSize = 8.0

        self.sourcePoint = QPointF()
        self.destination_point = QPointF()
        self.setAcceptedMouseButtons(Qt.NoButton)

        self.source().add_edge(self)
        self.destination().add_edge(self)
        self.adjust()

    @property
    def pen_color(self):
        return self._outline_color

    @property
    def brush_color(self):
        return self._color

    def source_node(self):
        return self.source()

    def set_source_node(self, node):
        self.source = weakref.ref(node)
        self.adjust()

    def dest_node(self):
        return self.destination()

    def set_destination_node(self, node):
        self.destination = weakref.ref(node)
        self.adjust()

    def adjust(self):
        if not self.source() or not self.destination():
            return

        line = QLineF(self.mapFromItem(self.source(), 0, 0),
                      self.mapFromItem(self.destination(), 0, 0))
        length = line.length()

        if length == 0.0:
            return

        # edge_offset = QtCore.QPointF(
        #     (line.dx() * 10) / length, (line.dy() * 10) / length)
        edge_offset = QPointF(0, 0)

        self.prepareGeometryChange()
        self.sourcePoint = line.p1() + edge_offset
        self.destination_point = line.p2() - edge_offset

    def boundingRect(self):
        if not self.source() or not self.destination():
            return QRectF()
        size = QSizeF(self.destination_point.x() - self.sourcePoint.x(),
                      self.destination_point.y() - self.sourcePoint.y())

        rect = QRectF(self.sourcePoint, size)

        output_rect = rect.normalized().adjusted(-self.arrowSize,
                                                 -self.arrowSize,
                                                 self.arrowSize,
                                                 self.arrowSize)
        return output_rect

    def paint(self, painter, option, widget):
        if not self.source() or not self.destination():
            return

        # add_source_arrow = False
        add_dest_arrow = True
        # Draw the line itself.
        line = QLineF(self.sourcePoint, self.destination_point)

        if line.length() == 0.0:
            return

        pen_width = 1
        painter.setPen(QPen(self.pen_color, pen_width,
                            Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawLine(line)

        # Draw the arrows if there's enough room.
        angle = math.acos(line.dx() / line.length())
        if line.dy() >= 0:
            angle = (2 * PI) - angle

        painter.setBrush(self.brush_color)
        # if add_source_arrow:
        #     sourceArrowP1 = self.sourcePoint + QtCore.QPointF(
        #         math.sin(angle + PI / 3) * self.arrowSize,
        #         math.cos(angle + PI / 3) * self.arrowSize)
        #     sourceArrowP2 = self.sourcePoint + QtCore.QPointF(
        #         math.sin(angle + PI - PI / 3) * self.arrowSize,
        #         math.cos(angle + PI - PI / 3) * self.arrowSize)
        #     painter.drawPolygon(
        #         QtGui.QPolygonF([line.p1(), sourceArrowP1, sourceArrowP2]))

        if add_dest_arrow:
            size = self.arrowSize
            angle1 = angle - PI / 3
            point1 = self.sourcePoint + QPointF(math.sin(angle1) * size,
                                                math.cos(angle1) * size)
            angle2 = angle - PI + PI / 3
            point2 = self.sourcePoint + QPointF(math.sin(angle2) * size,
                                                math.cos(angle2) * size)
            painter.drawPolygon(QPolygonF([line.p2(), point1, point2]))
