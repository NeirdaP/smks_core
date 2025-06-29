import weakref
from typing import Tuple, List

from qtpy.QtCore import QRect, Signal, Qt
from qtpy.QtGui import QBrush, QColor, QPen, QFont, QPainter
from qtpy.QtWidgets import QStyle, QGraphicsItem

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.graph_settings.enums import OutlineStyle
from smks_core.src.python.maths.vectors.data_formats import (Vector2)
from smks_core.src.colors.data_formats import Color
from smks_core.src.python.object_types import check_type
from smks_core.src.qt.widgets.graphics_items.sortable_graphics_item import (
    SortableGraphicsItem)


class SmartGraphicsItem(SortableGraphicsItem):
    """
    Abstract Graph Node used in Pymonk Graph view. Can have Edges linking
    toward children nodes and updates some models attributes when selected by
    user.
    Attributes:
        - color
        - graph
    Properties:
        - controller
        - models
        - label
    Methods:
        - set_controller
        - set_model
        - set_node_color
        - add_edge
        - update_edges
    subclassed event methods:
        - mousePressEvent
        - mouseReleaseEvent
        - hoverEnterEvent
        - hoverLeaveEvent
        - mouseDoubleClickEvent
    """
    Type = SortableGraphicsItem.Type + 1

    position_changed = Signal()

    # graph_node_is_hovered = Signal('_AbstractGraphNode')
    # graph_node_no_longer_hovered = Signal('_AbstractGraphNode')

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._label: str = 'Abstract Node'
        self._text_color: Color = Color(0, 0, 0, 1)  # BLACK
        self._fill_color: Color = Color(255, 255, 255, 1)  # WHITE
        self._outline_color: Color = Color(0, 0, 0, 1)  # BLACK
        self._pen_style: OutlineStyle = OutlineStyle.SOLID_LINE
        self._outline_width: int = 1
        self._corner_radius: int = 0
        self._margin: int = 1

        self._shape_rect: QRect = QRect()
        self._label_rect: QRect = QRect()
        self._splits = None

        self._edges: list = []  # should it be stored in the models instead?

        self.setFlags(QGraphicsItem.ItemIsMovable |
                      QGraphicsItem.ItemIsSelectable |
                      QGraphicsItem.ItemSendsGeometryChanges)
        self.setCacheMode(self.DeviceCoordinateCache)
        self.setZValue(1)
        self.setAcceptHoverEvents(True)

    # region Properties
    @property
    def corner_radii(self):
        return (self._corner_radius, ) *2

    @property
    def font(self):
        font = QFont()
        font.setWeight(400)
        font.setPointSize(5)
        font.setBold(True)
        return font

    @property
    def fill_q_color(self) -> QColor:
        if self._fill_color is None:
            return QColor(Qt.gray)
        return QColor(*self._fill_color)

    @property
    def outline_q_color(self) -> QColor:
        if self._outline_color is None:
            return QColor(Qt.black)
        return QColor(*self._outline_color)

    @property
    def text_q_color(self) -> QColor:
        if self._text_color is None:
            return QColor(Qt.black)
        return QColor(*self._text_color)

    @property
    def outline_width(self):
        return self._outline_width

    @property
    def text_width(self):
        return self.outline_width

    @property
    def text_option(self):
        raise NotImplementedError(f'Please implement text_option property for '
                                  f'{self}')

    @property
    def pen_style(self) -> Qt.PenStyle:
        if self._pen_style is OutlineStyle.SOLID_LINE:
            return Qt.SolidLine
        elif self._pen_style is OutlineStyle.DOT_LINE:
            return Qt.DotLine
        elif self._pen_style == 0:
            LOGGER.warning(f'Expected OutlineStyle, got: {self._pen_style}')
            return Qt.SolidLine
        elif self._pen_style == 1:
            LOGGER.warning(f'Expected OutlineStyle, got: {self._pen_style}')
            return Qt.DotLine
        raise RuntimeError('Expected OutlineStyle.SOLID_LINE or '
                           f'OutlineStyle.DOT_LINE, got: '
                           f'{self._pen_style}')

    @property
    def highlighted_fill_q_color(self):
        # return QColor(*self.highlighted_fill_color.value)
        # return self.fill_q_color.lighter(150)
        return QColor(Qt.white)

    @property
    def label(self) -> str:
        return self._label

    @property
    def margin(self):
        return self._margin

    @property
    def splits(self):
        return self._splits

    @property
    def shape_rect(self):
        return self._shape_rect

    @property
    def label_rect(self):
        return self._label_rect
    # endregion

    # region Public Methods
    def set_label(self, label: str):
        check_type(label, str, 'new_label')
        self._label = label
        self.setToolTip(label)

    def set_fill_color(self, color: Color):
        check_type(color, Color, 'color')
        self._fill_color = color.as_int

    def set_outline_color(self, outline_color: Color):
        check_type(outline_color, Color, 'outline_color')
        outline_color = outline_color.as_int
        self._outline_color = outline_color
        self._text_color = outline_color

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
        LOGGER.info(f'    Done setting {self} position at: {position}')

    def set_splits(self, splits: List[Tuple[Vector2, Vector2]]):
        self._splits = splits

    def set_corner_radius(self, radius: float):
        self._corner_radius = radius

    def set_margin(self, margin: int):
        self._margin = margin

    def set_shape_rect(self, top_x: int, top_y: int, width: int, height: int):
        self._shape_rect = QRect(top_x, top_y, width, height)

    def set_label_rect(self, top_x: int, top_y: int, width: int, height: int):
        self._label_rect = QRect(top_x, top_y, width, height)

    def set_pen_style(self, pen_style):
        self._pen_style = pen_style

    def add_edge(self, edge):
        self._edges.append(weakref.ref(edge))
        edge.adjust()

    def edges(self):
        return self._edges

    def update_edges(self):
        for edge in self._edges:
            edge().adjust()

    def boundingRect(self):
        return self.shape_rect

    def mousePressEvent(self, event):
        self.update()
        QGraphicsItem.mousePressEvent(self, event)

    def mouseReleaseEvent(self, event):
        self.update()
        QGraphicsItem.mouseReleaseEvent(self, event)

    def paint(self, painter, option, widget):
        """
        Paint method incomplete. Please use with subclassed behavior.
        """
        painter.setRenderHint(QPainter.Antialiasing)
        # Alternative Color when selected -------------------------------------
        if option.state & QStyle.State_Selected:
            q_color = self.highlighted_fill_q_color
        else:
            q_color = self.fill_q_color
        brush = QBrush(q_color)
        painter.setBrush(brush)

        # Text ----------------------------------------------------------------
        pen = QPen(self.text_q_color)
        pen.setWidth(self.text_width)
        pen.setStyle(self.pen_style)
        painter.setPen(pen)
        painter.setFont(self.font)
    # endregion

    # region Dunders
    def __repr__(self):
        return self.label
    # endregion
