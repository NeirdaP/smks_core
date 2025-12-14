from pathlib import Path

from maya import cmds

# Local Relative Imports
from .enums import FileMode
from .exceptions import FileModeError


def conform_starting_directory(starting_directory: str | Path=None):
    if starting_directory is None:
        starting_directory = ''
    elif isinstance(starting_directory, Path):
        starting_directory = starting_directory.name
    assert isinstance(starting_directory, str)
    return starting_directory


def file_dialog(
        file_mode: FileMode = FileMode.ANY_FILE,
        file_filter='Json Files (*.json);;All Files (*.*)',
        starting_directory: Path | str | None=None) \
        -> Path | list[Path] | None:
    """
    Open a Maya fileDialog2 to get a file path from user.
    Args:
        file_mode: int value.
        file_filter:
        starting_directory: optional starting directory when opening dialog.

    Returns:
        file path
    """

    starting_directory = conform_starting_directory(starting_directory)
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
