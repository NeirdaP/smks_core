from pathlib import Path
from typing import Any, Union, Optional

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QFrame, QWidget, QLayout, QCheckBox, QSpinBox,
                            QGraphicsItem)
from qtpy.QtGui import QColor, QPalette, QCursor

from smks_core.src.colors.data_formats import Color
from smks_core.src.colors.enums import PrefColor
from smks_core.src.logging import LOGGER, get_, Indent
from smks_core.src.pymonk.views.widgets.limb_type_combo_box import (
    LimbTypeComboBox)
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.qt.dialogs.confirm_dialog import ConfirmDialog
from smks_core.src.qt.dialogs.input_dialogs.file_path_input_dialog import (
    FilePathInputDialog)
from smks_core.src.exceptions import UserCancelledError
from smks_core.src.qt.widgets.context_menu import ContextMenu
from smks_core.src.qt.widgets.buttons.check_button import CheckButton
from smks_core.src.qt.widgets.combo_boxes.axis_2d_combo_box import (
    Axis2DComboBox)
from smks_core.src.qt.widgets.combo_boxes.axis_combo_box import (
    AxisComboBox)
from smks_core.src.qt.widgets.combo_boxes.sides_combo_box import (
    SidesComboBox)
from smks_core.src.qt.widgets.spin_boxes.smart_spin_box import SmartSpinBox

from smks_core.src.qt.dialogs.input_dialogs.rigging_name_input_dialog import (
    RiggingNameInputDialog)
from smks_core.src.qt.dialogs.creation_mode_dialog import(
    CreationModeDialog)


#  __             ___ ___ ___  ___
# |__)  /\  |    |__   |   |  |__
# |    /~~\ |___ |___  |   |  |___
class CustomPalette(object):
    """
    Custom Palette object that returns QPalette instance through a get
    public method.
    """

    def __init__(self, color: Color):
        """Constructor."""
        super().__init__()

        qcolor = QColor(*color.as_int_tuple())
        black = QColor(*PrefColor.BLACK.value.as_int_tuple())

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


def get_widget_value(widget: QWidget) -> Any:
    """
    Return the appropriate method to get desired output from given widget
    based on its type.
    Args:
        widget: PySide widget instance

    Returns:
        value
    """
    if isinstance(widget, (SidesComboBox, LimbTypeComboBox)):
        return widget.get()
    elif isinstance(widget, (AxisComboBox, Axis2DComboBox)):
        return widget.get_axis_vec()
    elif isinstance(widget, QSpinBox):
        return widget.value()
    elif isinstance(widget, QCheckBox):
        return widget.isChecked()
    else:
        raise ValueError(f'Unable to get value from widget {widget}.')


def get_widget_signal(widget: QWidget) -> Signal:
    """
    Return the appropriate method to get desired output from given widget
    based on its type.
    Args:
        widget: PySide widget instance

    Returns:
        value
    """
    if isinstance(widget, (SidesComboBox, LimbTypeComboBox)):
        return widget.get()
    elif isinstance(widget, (AxisComboBox, Axis2DComboBox)):
        return widget.get_axis_vec()
    elif isinstance(widget, QSpinBox):
        return widget.valueChanged
    elif isinstance(widget, QCheckBox):
        return widget.stateChanged
    else:
        raise ValueError(f'Unable to get value from widget {widget}.')


def set_widget_value(widget: QWidget, value: Any):
    """
    Uses the appropriate method from given widget, based on its type, to
    set it's new current value from value argument.
    Args:
        widget: PySide widget instance
        value: new value to set for the given widget

    Raises:
        ValueError: if widget is of an unexpected type.
    """
    widget.setVisible(True)
    widget.setEnabled(True)

    if isinstance(widget, (AxisComboBox, Axis2DComboBox)):
        return widget.set_current_axis(value)
    elif isinstance(widget, SidesComboBox):
        LOGGER.info(f'value: {value}')
        value = value.capitalize()
        return widget.setCurrentText(value)
    elif isinstance(widget, LimbTypeComboBox):
        return widget.setCurrentText(value)
    elif isinstance(widget, QSpinBox):
        return widget.setValue(value)
    elif isinstance(widget, QCheckBox):
        return widget.setChecked(value)
    elif isinstance(widget, CheckButton):
        return widget.setChecked(value)
    raise ValueError(f'Unable to set value {value} for widget {widget}.')


def mark_widget(
        widget: Union[CheckButton, Axis2DComboBox, AxisComboBox,
        SmartSpinBox]):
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


def get_base_name_from_user(prefilled_name: str=None, parent=None) -> str:
    """
    Create a NameInputDialog instance to ask user a name input and
    returns it.
    Args:
        prefilled_name: prefilled name to put in the text line
        parent: optional parent widget for the Name Input Dialog

    Returns:
        name str

    Raises:
        RuntimeError: if user does not validate their input.
    """
    name_dialog = RiggingNameInputDialog(prefilled_name, parent=parent)
    if name_dialog.exec_():
        return name_dialog.textValue()
    raise UserCancelledError('Cancelled by user.')


def get_creation_mode_from_user(items):
    new_dialog = CreationModeDialog(len(items))
    user_choice = new_dialog.exec_()
    if not user_choice:
        LOGGER.warning('Aborted by user')
        return False
    else:
        return user_choice


def get_file_path_from_user(pre_filled_file_path=None) -> Path:
    file_path_dialog = FilePathInputDialog(pre_filled_file_path)
    if file_path_dialog.exec_():
        file_path = file_path_dialog.path
        LOGGER.info(f'file_path: {file_path}')
        return file_path


def get_user_confirm(message: str) -> bool:
    """
    Args:
        message: message string

    Returns:
        True if user accepts

    Raises:
        UserCancelledError: if user does not accept
    """
    confirm_dialog = ConfirmDialog(message)
    if not confirm_dialog.exec_():
        raise UserCancelledError('Export cancelled by user.')
    return True


def get_file_override_user_confirm(destination_file_path):
    message = (f'destination_file_path already exists:\n'
               f'{destination_file_path}\n\n'
               f'Do you want to override it?')
    get_user_confirm(message)


def place_and_open_context_menu(menu: ContextMenu) -> Optional[str]:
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


# def find_attribute(widget, attribute, indent=0):
#     """
#     Recursively searches for a specific attribute in a widget hierarchy.
#
#     :param widget: The starting widget to search in.
#     :param attribute: The name of the attribute to search for.
#     :return: A list of widgets that have the specified attribute.
#     """
#     ind = Indent(indent)
#     LOGGER.info(f'{ind.nt()}finding attribute {attribute} from widget:'
#                 f' {widget}')
#
#     if hasattr(widget, attribute):
#         LOGGER.info(f'{ind.nt(2)}widget hasattr: {attribute}!')
#         LOGGER.info(f'{ind.nt(3)}returning widget: {widget}')
#         return widget
#
#     # LOGGER.info(f'{ind.nt(1)}type(widget): {type(widget)}')
#     is_q_widget = isinstance(widget, QWidget)
#     is_q_layout = isinstance(widget, QLayout)
#     # LOGGER.info(f'{ind.nt(1)}is_q_widget: {is_q_widget}')
#     # LOGGER.info(f'{ind.nt(1)}is_q_layout: {is_q_layout}')
#
#     if is_q_widget:
#         layout = widget.layout()
#     elif is_q_layout:
#         layout = widget
#
#     LOGGER.info(f'{ind.nt(3)}layout: {layout}')
#
#     if not layout:
#         raise NoLayoutError(f'Unable to find a Layout from widget: {widget}')
#
#     if layout:
#         widgets = get_widgets_from_layout(layout)
#         print_list(widgets, 'widget')
#
#         for _widget in widgets:
#             result = find_attribute(_widget, attribute)
#             if result:
#                 return result
#     else:
