from __future__ import annotations

# Qtpy
from qtpy.QtWidgets import (QFrame, QWidget, QLayout, QGraphicsItem)
from qtpy.QtGui import QColor, QPalette, QCursor

# Core
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent

# Core - Maths
from smks_core.src.smks_utils.maths import Vector2

# Core - Qt - Enums
from smks_core.src.qt.enums import PrefQColor

# Core - Qt - Widgets
from smks_core.src.qt.widgets.buttons.check_button import CheckButton
from smks_core.src.qt.widgets.combo_boxes.axis_2d_combo_box import (
    Axis2DComboBox)
from smks_core.src.qt.widgets.combo_boxes.axis_combo_box import AxisComboBox
from smks_core.src.qt.widgets.context_menu import ContextMenu
from smks_core.src.qt.widgets.spin_boxes.smart_spin_box import SmartSpinBox


class CustomPalette:
    """
    Custom Palette object that returns QPalette instance through a get
    public method.
    """

    def __init__(self, color: Color):
        """Constructor."""
        qcolor = QColor(*color.as_int)
        black = PrefQColor.BLACK.value

        self.palette = QPalette(qcolor)
        self.palette.setColor(QPalette.Base, qcolor)
        self.palette.setColor(QPalette.Text, black)

    def get(self):
        """Get Q Palette."""
        return self.palette


def create_separator(shape=QFrame.HLine, shadow=QFrame.Sunken):
    sep = QFrame()
    sep.setFrameShape(shape)
    sep.setFrameShadow(shadow)
    return sep


def get_widget_attr(widget, attr, recursive=True):
    LOGGER.info(f'Looking for {widget}.{attr}...')
    if hasattr(widget, attr):
        widget_attr = getattr(widget, attr)
        LOGGER.info(f'{get_(1)}Returning widget_attr: {widget_attr}')
        return widget_attr

    if recursive:
        LOGGER.info(f'recursive: {recursive}')
        children = widget.children()
        LOGGER.info(f'children: {children}')
        # for child in children:
        #     LOGGER.info(f'{get_(1)}child: {child}')
        #     return get_widget_attr(child, attr, recursive=recursive)


def get_widgets_from_layout(layout: QLayout, indent: int=0) -> list:
    ind = Indent(indent)
    # return [layout.itemAt(i) for i in range(layout.count())]
    widgets = []
    for i in range(layout.count()):
        LOGGER.info(f'{ind.nt(1)}i: {i}')
        item = layout.itemAt(i)
        LOGGER.info(f'{ind.nt(2)}item: {item}')
        _widget = item.widget()
        LOGGER.info(f'{ind.nt(3)}_widget: {_widget}')
        _layout = item.layout()
        LOGGER.info(f'{ind.nt(3)}_layout: {_layout}')
        if _widget:
            widgets.append(_widget)
        elif _layout:
            widgets.append(_layout)
    return widgets


def mark_widget(
        widget: CheckButton | Axis2DComboBox | AxisComboBox | SmartSpinBox):
    """
    Mark widget as disturbed. Used when trying to display contradictory values.
    """
    LOGGER.info(f'marking widget: {widget}')
    widget.setEnabled(True)
    widget.set_marked(True)


def unmark_widget(widget: QWidget):
    widget.set_marked(False)


def get_abs_position(relative_position: Vector2,
                     offset: Vector2=(0, 0),
                     parent_node: QGraphicsItem=None) -> Vector2:
    """
    Get absolute position from relative position the given node at given
    position and update its edges.
    Args:
        relative_position: 2d vector position (x, y)
        offset: 2d vector offset (x, y)
        parent_node: optional parent node, if any.

    Returns:
        Absolute position 2d vector (x, y)
    """
    if relative_position == (0, 0):
        # Get absolute position
        if parent_node:
            x_offset, y_offset = offset
            abs_position = (parent_node.pos().x() + x_offset,
                            parent_node.pos().y() + y_offset)
        else:
            abs_position = offset
    else:
        abs_position = relative_position
    return abs_position


def get_relative_position(absolute_position: Vector2,
                          offset: Vector2=(0, 0),
                          parent_node: QGraphicsItem=None):
    """
    Get relative position from given absolute position.
    Args:
        absolute_position: x, y position
        offset: x, y offset
        parent_node: optional parent node, if any.

    Returns: absolute position
    """
    if absolute_position == (0, 0):
        # Get relative position
        if parent_node:
            x_offset, y_offset = offset
            relative_position = (
                absolute_position[0] - parent_node.pos().x() + x_offset,
                absolute_position[1] - parent_node.pos().y() + y_offset)
        else:
            relative_position = offset
    else:
        relative_position = absolute_position
    return relative_position


def place_and_open_context_menu(menu: ContextMenu) -> str | None:
    """
    Places and opens the context menu.

    Args:
        menu ([`BaseContextMenu`]): The context menu.

    Returns:
        [str]: The text of the selected action.

    Raises:
        `UserCancelledWarning` if the user cancels the context menu.
    """
    position = menu.pos()
    menu.move(position.x() + 1, position.y() + 1)
    selected_q_action = menu.exec_(QCursor.pos())
    if selected_q_action:
        return selected_q_action.text()
    else:
        return None


def get_wrap_instance():
    """
    Dynamically finds and returns the correct 'wrapInstance' function
    based on the current Maya version and environment.
    """
    # 1. Try Maya 2025+ (PySide6 / Shiboken6)
    try:
        from shiboken6 import wrapInstance
        return wrapInstance
    except ImportError:
        pass

    # 2. Try Supamonks specific PySide2 environment (Shiboken2)
    try:
        from shiboken2 import wrapInstance
        return wrapInstance
    except ImportError:
        pass

    # 3. Try Standard Maya PySide2 (Shiboken)
    try:
        from shiboken import wrapInstance
        return wrapInstance
    except ImportError:
        pass

    print("Warning: wrapInstance could not be found in any known module.")
    return None
