# Standard Libraries
from pathlib import Path

# Maya
from maya import cmds

# Core
from smks_core.src.exceptions import UserPathError

# Core - Utils
from smks_core.src.smks_utils.linguistics import plural

# Core - Maya
from smks_core.src.maya.core.nodes.selection_utils import (
    activate_selection_order_tracking)
from smks_core.src.maya.core.nodes.dg.deformers.utils import (
    add_geometries_to_deformer)

# Core - Qt
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog

# Local Relative Imports
from .dialogs import file_dialog
from .enums import FileMode, SelectType
from .messages import display_hud_message


def prompt_user_and_add_geometries_to_wire(geometries: list[str], wire: str):
    plr = plural(geometries, singular_noun='geometry')
    label = f'geometr{plr}'
    dialog = RoundedConfirmDialog(f'Do you want to add {len(geometries)} {label} to '
                           f'the {wire} deformer?')
    if dialog.exec_():
        add_geometries_to_deformer(geometries, wire)


def activate_selection_order_tracking_and_display_message(
        message: str='Now Tracking The Selection Order...'):
    """Activate Selection Order Tracking."""
    activate_selection_order_tracking()
    display_hud_message(message)


def set_select_type(select_type: SelectType):
    kwargs = {}
    if select_type is SelectType.ALL:
        kwargs["allObjects"] = True
    elif select_type is SelectType.NONE:
        kwargs["allObjects"] = False
    elif select_type is SelectType.HANDLE:
        kwargs["handle"] = True
    elif select_type is SelectType.JOINT:
        kwargs["joint"] = True
    elif select_type is SelectType.CURVE:
        kwargs["curve"] = True
    elif select_type is SelectType.SURFACE:
        kwargs["surface"] = True
    elif select_type is SelectType.DEFORMERS:
        kwargs["deformer"] = True
    elif select_type is SelectType.DYNAMIC:
        kwargs["dynamic"] = True
    elif select_type is SelectType.RENDERING:
        kwargs["rendering"] = True
    elif select_type is SelectType.MISCELLANEOUS:
        kwargs["miscellaneous"] = True

    print(f"{kwargs=}")
    cmds.selectType(**kwargs)


def get_existing_file_path_from_user(
        starting_directory: str | Path=None) -> Path:
    """
    Args:
        starting_directory:

    Returns:
        Single existing Path instance.

    Raises:
        UserPathError: if returned path is None.
    """
    user_file_path = file_dialog(FileMode.SINGLE_EXISTING_FILE,
                                 starting_directory)
    if user_file_path is None:
        raise UserPathError('No path selected by user.')
    return user_file_path


def get_any_file_path_from_user(starting_directory: str | Path=None) -> Path:
    """
    Args:
        starting_directory:

    Returns:
        An already existing or not yet existing user defined file path.
    """
    return file_dialog(FileMode.ANY_FILE, starting_directory)


def get_user_text_input(label: str='text'):
    """
    Open a promptDialog to get a text input from user.
    Args:
        label:

    Returns:
        string output
    """
    class Button:
        OK = 'OK'
        CANCEL = 'Cancel'

    title = label.capitalize()
    message = f'Please enter a {label}:'
    result = cmds.promptDialog(title=title,
                               message=message,
                               button=[Button.OK, Button.CANCEL],
                               defaultButton=Button.OK,
                               cancelButton=Button.CANCEL,
                               dismissString=Button.CANCEL)

    if result == Button.OK:
        user_input = cmds.promptDialog(query=True, text=True)
        return user_input
    else:
        return None
