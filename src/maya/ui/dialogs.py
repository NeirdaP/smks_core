from pathlib import Path
from typing import Union, List, Optional

from maya import cmds

from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.maya.ui.exceptions import FileModeError
from smks_core.src.python.object_types import check_type
from smks_core.src.exceptions import UserPathError, UserCancelledError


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


def file_dialog(file_mode: FileMode = FileMode.ANY_FILE,
                file_filter='Json Files (*.json);;All Files (*.*)',
                starting_directory: str=None) \
        -> Optional[Union[Path, List[Path]]]:
    """
    Open a Maya fileDialog2 to get a file path from user.
    Args:
        file_mode: int value.
        file_filter:
        starting_directory: optional starting directory when opening dialog.

    Returns:
        file path
    """
    if starting_directory is None:
        starting_directory = ''
    paths = cmds.fileDialog2(fileFilter=file_filter,
                             dialogStyle=2,
                             fileMode=file_mode.value,
                             startingDirectory=starting_directory)
    if paths is None:
        return None

    paths = [Path(_) for _ in paths]
    if file_mode is FileMode.MULTIPLE_EXISTING_FILES:
        return paths
    elif file_mode in (FileMode.ANY_FILE, FileMode.SINGLE_EXISTING_FILE,
                     FileMode.DIR_NAME, FileMode.DIR_NAME_FILES_VISIBLE):
        return paths[0]
    else:
        raise FileModeError(f'Unexpected file mode: {file_mode}')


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
