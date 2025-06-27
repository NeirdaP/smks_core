from qtpy.QtWidgets import QGraphicsView, QGraphicsRectItem
from qtpy.QtGui import QPainter, QColor, QBrush, QPen
from qtpy.QtCore import QRectF, Qt

from smks_core.src.logging.singletons import LOGGER
from .graph_items.anim_graph_nodes import AnimGraphNode

from .graphics_view import GraphicsView


class SelectionSquare(QGraphicsRectItem):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        white = (255, 255, 255)
        alpha = 255
        pen = QPen(QColor(*white, alpha))
        pen.setStyle(Qt.DashLine)
        pen.setWidth(1)
        self.setPen(pen)

        yellow = (255, 255, 0)
        alpha = 0
        brush = QBrush(QColor(*yellow, alpha))
        self.setBrush(brush)


class SquareSelectionGraphicsView(GraphicsView):
    tab_label = 'Picker'

    def __init__(self, scene, asset_name=None, parent=None):
        super().__init__(scene, asset_name, parent=parent)
        self.selection_square = None

        self.alt_pressed = False
        self.shift_pressed = False
        self.horizontal_value = 0
        self.vertical_value = 0

        self.origin = (0, 0)
        self.setDragMode(QGraphicsView.RubberBandDrag)
        self.setRenderHint(QPainter.Antialiasing)

    def highlight_items(self):
        # self.scene().clearSelection()
        [item.setSelected(True)
         for item in self.scene().items(self.selection_square.rect().toRect())
         if isinstance(item, AnimGraphNode)]

    def mousePressEvent(self, event):
        LOGGER.info(f'even: {event}')
        if event.button() == Qt.LeftButton:
            self.origin = self.mapToScene(event.pos())
            if self.selection_square:
                self.scene().removeItem(self.selection_square)
            self.selection_square = SelectionSquare()
            self.selection_square.setZValue(1000)
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.selection_square:
            end = self.mapToScene(event.pos())
            rect = QRectF(self.origin, end).normalized()
            self.selection_square.setRect(rect)
            self.scene().addItem(self.selection_square)

            if event.modifiers() & Qt.ShiftModifier:
                self.shift_pressed = True
            else:
                self.shift_pressed = False
                self.scene().clearSelection()
            self.highlight_items()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self.selection_square:
            self.scene().removeItem(self.selection_square)
            width = self.selection_square.rect().width()
            height = self.selection_square.rect().height()
            if not width or not height:
                if event.modifiers() & Qt.ShiftModifier:
                    self.shift_pressed = True
                else:
                    self.shift_pressed = False
                    self.scene().clearSelection()
                # self.scene().clearSelection()
                # Get the item underneath the cursor
                item_under_cursor = self.scene().itemAt(self.origin,
                                                        self.transform())
                # Do something with the item_under_cursor
                if isinstance(item_under_cursor, AnimGraphNode):
                    item_under_cursor.setSelected(True)  # Select the item
            self.selection_square = None

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Alt:
            self.alt_pressed = True
        else:
            return super().keyPressEvent(event)
