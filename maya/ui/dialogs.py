from enum import Enum
from typing import Union, List

from maya import cmds


class FileMode(Enum):
    """
    Indicate what the dialog is to return.
    0 Any file, whether it exists or not.
    1 A single existing file.
    2 The name of a directory. Both directories and files are displayed in the
    dialog.
    3 The name of a directory. Only directories are displayed in the dialog.
    4 Then names of one or more existing files.
    """
    ANY_FILE = 0
    SINGLE_EXISTING_FILE = 1
    DIR_NAME_FILES_VISIBLE = 2
    DIR_NAME = 3
    MULTIPLE_EXISTING_FILES = 4


def file_dialog(file_mode: FileMode=FileMode.ANY_FILE,
                starting_directory: str=None) -> Union[str, List[str]]:
    """
    Open a Maya fileDialog2 to get a file path from user.
    Args:
        file_mode: int value.
        starting_directory: optional starting directory when opening dialog.

    Returns:
        file path
    """
    if starting_directory is None:
        starting_directory = ''
    paths = cmds.fileDialog2(fileFilter='Json Files (*.json);;All Files (*.*)',
                             dialogStyle=2, fileMode=file_mode.value,
                             startingDirectory=starting_directory)
    if file_mode in (FileMode.ANY_FILE, FileMode.SINGLE_EXISTING_FILE,
                     FileMode.DIR_NAME, FileMode.DIR_NAME_FILES_VISIBLE):
        return paths[0]
    return paths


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
