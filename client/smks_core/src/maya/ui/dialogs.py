from pathlib import Path
from typing import Union, List, Optional

from maya import cmds

from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.maya.ui.exceptions import FileModeError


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
