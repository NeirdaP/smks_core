from pathlib import Path
from typing import Union, Optional

from maya import cmds

from smks_core.src.exceptions import UserPathError
from smks_core.src.maya.ui.dialogs import file_dialog
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.smks_utils.python.object_types import check_type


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


def get_file_path_from_user(
        file_mode: FileMode=FileMode.ANY_FILE,
        starting_directory: Union[str, Path]=None) -> Optional[Path]:
    """
    Open a maya file dialog to get a file path from user.
    Args:
        file_mode: True for load/open mode, False for write/save mode.
        starting_directory: starting directory when opening dialog.

    Returns:
        Single file path
    """
    file_path = file_dialog(file_mode=file_mode,
                            starting_directory=str(starting_directory))
    if file_path is None:
        return None
    check_type(file_path, Path, 'file_path')
    return Path(file_path)


def get_existing_file_path_from_user(
        starting_directory: Union[str, Path]=None) -> Path:
    user_file_path = get_file_path_from_user(FileMode.SINGLE_EXISTING_FILE,
                                             starting_directory)
    if user_file_path is None:
        raise UserPathError('No path selected by user.')
    return user_file_path


def get_any_file_path_from_user(
        starting_directory: Union[str, Path]=None) -> Path:
    """
    Args:
        starting_directory:

    Returns:
        An already existing or not yet existing user defined file path.
    """
    return get_file_path_from_user(FileMode.ANY_FILE, str(starting_directory))
