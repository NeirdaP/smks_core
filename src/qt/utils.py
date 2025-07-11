from pathlib import Path
from typing import Any, Union, Optional

from qtpy.QtWidgets import (QFrame, QWidget, QLayout, QCheckBox, QSpinBox,
                            QGraphicsItem)
from qtpy.QtGui import QColor, QPalette, QCursor

from smks_core.src.colors.data_formats import Color
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.indent import Indent
from smks_core.src.maya.rigging.smart_create import Mode
from smks_core.src.pymonk.views.widgets.limb_type_combo_box import (
    LimbTypeComboBox)
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.qt.dialogs.choice_dialog import RoundedChoiceDialog
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.dialogs.input_dialogs.file_path_input_dialog import (
    FilePathInputDialog)
from smks_core.src.exceptions import UserCancelledError
from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)
from smks_core.src.qt.enums import PrefQColor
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


def mark_widget(widget: Union[
    CheckButton, Axis2DComboBox, AxisComboBox, SmartSpinBox]):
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


def get_creation_mode_from_user(items, parent=None) -> Optional[Mode]:
    """
    Args:
        items:
        parent:

    Returns:
        Mode

    Raises:
        ValueError: if user cancels or closes the dialog.
    """
    new_dialog = CreationModeDialog(len(items), parent=parent)
    user_choice = new_dialog.exec_()
    LOGGER.info(f'user_choice: {user_choice}')
    if not user_choice:
        return None

    selected_option = Mode(user_choice)
    LOGGER.info(f'User selected: {selected_option.name}')
    return selected_option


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
    # confirm_dialog = ConfirmDialog(message)
    confirm_dialog = RoundedConfirmDialog(message)
    if not confirm_dialog.exec_():
        raise UserCancelledError('Export cancelled by user.')
    return True


def get_user_choice(message: str) -> bool:
    # confirm_dialog = ConfirmDialog(message)
    confirm_dialog = RoundedChoiceDialog(message)
    if confirm_dialog.exec_():
        LOGGER.info('user_choice: Yes')
        return True

    LOGGER.info('user_choice: No')
    return False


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


def get_name_from_user(prefilled: str=None, entry_type=None,
                       parent: QWidget=None) -> str:
    """
    Run an InputDialog to ask the User to type a name
    Args:
        prefilled: optional text value. Defaults to ''.
        entry_type: optional entry type. Defaults to 'name'.
        parent: optional parent widget. Defaults to None

    Returns:
        User defined name.
    """
    if prefilled is None:
        prefilled = ''

    if entry_type is None:
        entry_type = 'name'

    name_dialog = NameInputDialog(title=entry_type.capitalize(),
                                  label_text=f'Enter {entry_type}',
                                  text_value=prefilled, parent=parent)
    if name_dialog.exec_():
        name = name_dialog.textValue()
        return name
    else:
        raise NameError(f'Unable to get {entry_type} from user.')
