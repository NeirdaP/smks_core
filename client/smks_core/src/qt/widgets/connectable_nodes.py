import weakref
import math
import random

from qtpy.QtWidgets import QGraphicsItem, QStyle, QGraphicsView, QGraphicsScene
from qtpy.QtCore import QPointF, Qt, QLineF, QRectF, QSizeF
from qtpy.QtGui import QPen, QPolygonF, QColor, QBrush, QTextOption, QPainter


class Edge(QGraphicsItem):
    Pi = math.pi
    TwoPi = 2.0 * Pi

    Type = QGraphicsItem.UserType + 2

    def __init__(self, sourceNode, destNode):
        QGraphicsItem.__init__(self)

        self.arrowSize = 8.0
        self.sourcePoint = QPointF()
        self.destPoint = QPointF()
        self.setAcceptedMouseButtons(Qt.NoButton)
        self.source = weakref.ref(sourceNode)
        self.dest = weakref.ref(destNode)
        self.source().addEdge(self)
        self.dest().addEdge(self)
        self.adjust()

    def type(self):
        return Edge.Type

    def sourceNode(self):
        return self.source()

    def setSourceNode(self, node):
        self.source = weakref.ref(node)
        self.adjust()

    def destNode(self):
        return self.dest()

    def setDestNode(self, node):
        self.dest = weakref.ref(node)
        self.adjust()

    def adjust(self):
        if not self.source() or not self.dest():
            return

        line = QLineF(self.mapFromItem(self.source(), 0, 0),
                      self.mapFromItem(self.dest(), 0, 0))
        length = line.length()

        if length == 0.0:
            return

        # edgeOffset = QtCore.QPointF(
        #     (line.dx() * 10) / length, (line.dy() * 10) / length)
        edgeOffset = QPointF(0, 0)

        self.prepareGeometryChange()
        self.sourcePoint = line.p1() + edgeOffset
        self.destPoint = line.p2() - edgeOffset

    def boundingRect(self):
        if not self.source() or not self.dest():
            return QRectF()

        size = QSizeF(
            self.destPoint.x() - self.sourcePoint.x(),
            self.destPoint.y() - self.sourcePoint.y())

        rect = QRectF(self.sourcePoint, size)

        output_rect = rect.normalized().adjusted(
            -self.arrowSize, -self.arrowSize, self.arrowSize, self.arrowSize)

        return output_rect

    def paint(self, painter, option, widget):
        if not self.source() or not self.dest():
            return

        add_source_arrow = False
        add_dest_arrow = True
        # Draw the line itself.
        line = QLineF(self.sourcePoint, self.destPoint)

        if line.length() == 0.0:
            return

        penWidth = 1
        painter.setPen(QPen(Qt.lightGray, penWidth, Qt.SolidLine,
                            Qt.RoundCap, Qt.RoundJoin))
        painter.drawLine(line)

        # Draw the arrows if there's enough room.
        angle = math.acos(line.dx() / line.length())
        if line.dy() >= 0:
            angle = Edge.TwoPi - angle

        painter.setBrush(Qt.darkGray)
        if add_source_arrow:
            sourceArrowP1 = self.sourcePoint + QPointF(
                math.sin(angle + Edge.Pi / 3) * self.arrowSize,
                math.cos(angle + Edge.Pi / 3) * self.arrowSize)
            sourceArrowP2 = self.sourcePoint + QPointF(
                math.sin(angle + Edge.Pi - Edge.Pi / 3) * self.arrowSize,
                math.cos(angle + Edge.Pi - Edge.Pi / 3) * self.arrowSize)
            painter.drawPolygon(
                    QPolygonF([line.p1(), sourceArrowP1, sourceArrowP2]))

        if add_dest_arrow:
            destArrowP1 = self.sourcePoint + QPointF(
                math.sin(angle - Edge.Pi / 3) * self.arrowSize,
                math.cos(angle - Edge.Pi / 3) * self.arrowSize)
            destArrowP2 = self.sourcePoint + QPointF(
                math.sin(angle - Edge.Pi + Edge.Pi / 3) * self.arrowSize,
                math.cos(angle - Edge.Pi + Edge.Pi / 3) * self.arrowSize)
            painter.drawPolygon(
                    QPolygonF([line.p2(), destArrowP1, destArrowP2]))


class Node(QGraphicsItem):
    Type = QGraphicsItem.UserType + 1

    def __init__(self, graphWidget, label=None):
        QGraphicsItem.__init__(self)

        # Label
        self.label = 'New_node#'
        if label:
            self.label = label

        # Size
        self.node_width = 60
        self.node_height = 30
        self.update_center()

        # Color
        self.color = Qt.yellow

        # Segments
        self.segments = 1

        self.graph = weakref.ref(graphWidget)
        self.edgeList = []
        self.newPos = QPointF()
        self.setFlag(QGraphicsItem.ItemIsMovable)
        self.setFlag(QGraphicsItem.ItemIsSelectable)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges)

        # self.setCacheMode(self.DeviceCoordinateCache)
        self.setCacheMode(QGraphicsItem.DeviceCoordinateCache)

        self.setZValue(1)

    def update_center(self):
        self.center_x = self.node_width * -.5
        self.center_y = self.node_height * -.5

    def type(self):
        return Node.Type

    def addEdge(self, edge):
        self.edgeList.append(weakref.ref(edge))
        edge.adjust()

    def edges(self):
        return self.edgeList

    def boundingRect(self):
        return QRectF(self.center_x, self.center_y, self.node_width,
                      self.node_height * self.segments)

    # def shape(self):
    #     path = QtGui.QPainterPath()
    #     path.addEllipse(-10, -10, 20, 20)
    #     return path

    def set_node_color(self, color):
        if self.color != 'yellow':
            if color == 'green':
                self.color = Qt.darkGreen
            elif color == 'blue':
                self.color = Qt.darkBlue
            elif color == 'red':
                self.color = Qt.darkRed
        # self.update(self.boundingRect())

    def set_segments(self, segments):
        self.segments = segments
        self.update_center()

    def paint(self, painter, option, widget):
        corner_radius_x = 10
        corner_radius_y = 10

        painter.setPen(Qt.NoPen)
        painter.setBrush(Qt.darkGray)
        painter.drawRoundedRect(
            self.node_width * -.5, self.node_height * -.5,
            self.node_width, self.node_height,
            corner_radius_x, corner_radius_y)

        # Alternative Color when selected -------------------------------------
        color = QColor(self.color)
        # if option.state & QtWidgets.QStyle.State_Sunken:
        #     color = QtGui.QColor(self.color).lighter(200)
        if option.state & QStyle.State_Selected:
            color = QColor(self.color).lighter(200)
        else:
            color = QColor(self.color)
        painter.setBrush(QBrush(color))

        # Text ----------------------------------------------------------------
        margin = 10
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignCenter)
        text_option.setWrapMode(QTextOption.WrapAnywhere)
        label_rect = QRectF(self.node_width * -.5 + margin,
                            self.node_height * -.5 + margin,
                            self.node_width - margin * 2,
                            self.node_height * self.segments - margin * 2)
        painter.setPen(QPen(Qt.black, 0))
        painter.drawRoundedRect(self.center_x, self.center_y, self.node_width,
                                self.node_height * self.segments,
                                corner_radius_x, corner_radius_y)
        painter.drawText(label_rect, self.label, text_option)

        # Segments ------------------------------------------------------------
        if self.segments:
            point1 = QPointF(self.node_width * -.5, self.node_height * 3)
            point2 = QPointF(self.node_width * .5, self.node_height * 3)
            painter.setPen(QPen(Qt.black, 0))
            painter.drawLine(point1, point2)

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemPositionChange:
            for edge in self.edgeList:
                edge().adjust()
            self.graph().itemMoved()

        return QGraphicsItem.itemChange(self, change, value)

    def mousePressEvent(self, event):
        self.update()
        QGraphicsItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QGraphicsItem.mouseReleaseEvent(self, event)


class GraphWidget(QGraphicsView):
    def __init__(self):
        QGraphicsView.__init__(self)

        self.timerId = 0
        self.nodes = []

        scene = QGraphicsScene(self)
        scene.setItemIndexMethod(QGraphicsScene.NoIndex)
        scene.setSceneRect(-200, -200, 400, 400)
        self.setScene(scene)
        self.setCacheMode(QGraphicsView.CacheBackground)
        self.setRenderHint(QPainter.Antialiasing)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorViewCenter)
        scene.selectionChanged.connect(self._scene_selection_changed)
        self.setDragMode(self.ScrollHandDrag)

        root_node = self.create_node(label='Root')
        spine_node = self.create_node(
            label='Anticonstitutionnellement', parent_node=root_node)
        neck_node = self.create_node(label='Neck', parent_node=spine_node)

        spine_node.set_segments(3)
        neck_node.set_segments(2)

        root_node.setPos(0, 0)
        spine_node.setPos(50, 40)
        neck_node.setPos(100, 80)

        root_node.set_node_color('green')
        spine_node.set_node_color('red')
        neck_node.set_node_color('blue')

        self.scale(0.8, 0.8)
        self.setMinimumSize(400, 400)
        self.setWindowTitle(self.tr("Automonk"))

    def _scene_selection_changed(self):
        selected_items = self.scene().selectedItems()

    def create_node(self, label='New_node#', parent_node=None):
        node = Node(self, label=label)
        self.scene().addItem(node)
        if parent_node:
            self.scene().addItem(Edge(parent_node, node))
        self.nodes.append(node)
        return node

    def itemMoved(self):
        if not self.timerId:
            self.timerId = self.startTimer(1000 / 25)

    def keyPressEvent(self, event):
        key = event.key()

        if key == Qt.Key_Up:
            self.centerNode.moveBy(0, -20)
        elif key == Qt.Key_Down:
            self.centerNode.moveBy(0, 20)
        elif key == Qt.Key_Left:
            self.centerNode.moveBy(-20, 0)
        elif key == Qt.Key_Right:
            self.centerNode.moveBy(20, 0)
        elif key == Qt.Key_Plus:
            self.scaleView(1.2)
        elif key == Qt.Key_Minus:
            self.scaleView(1 / 1.2)
        elif key == Qt.Key_Space or key == Qt.Key_Enter:
            for item in list(self.scene().items()):
                if isinstance(item, Node):

                    # qrand() deprecated in PySide6
                    # item.setPos(-150 + qrand() % 300, -150 + qrand() % 300)
                    item.setPos(-150 + random.randint(0, 299),
                                -150 + random.randint(0, 299))
        else:
            QGraphicsView.keyPressEvent(self, event)

    def wheelEvent(self, event):
        self.scaleView(math.pow(2.0, event.delta() / 240.0))

    def drawBackground(self, painter, rect):
        # Shadow.
        sceneRect = self.sceneRect()

        # Text.
        textRect = QRectF(sceneRect.left() + 4, sceneRect.top() + 4,
                          sceneRect.width() - 4, sceneRect.height() - 4)
        message = self.tr("Supermoine")

        font = painter.font()
        font.setBold(True)
        font.setPointSize(14)
        painter.setFont(font)
        painter.setPen(Qt.green)
        painter.drawText(textRect, message)

    def scaleView(self, scaleFactor):
        factor = self.matrix().scale(
            scaleFactor, scaleFactor).mapRect(QRectF(0, 0, 1, 1)).width()

        if factor < 0.07 or factor > 100:
            return

        self.scale(scaleFactor, scaleFactor)
