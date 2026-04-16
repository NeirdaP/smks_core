from __future__ import annotations

from pathlib import Path

from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER


# Local Relative Imports
from .enums import FileMode
from .exceptions import FileModeError


def normalize_starting_directory(starting_directory: str | Path=None) -> str:
    if starting_directory is None:
        return ''
    elif isinstance(starting_directory, str):
        return starting_directory
    elif isinstance(starting_directory, Path):
        return str(starting_directory)
    raise TypeError(f"Expected either a str or a Path, got: "
                    f"{starting_directory=} of type: "
                    f"{type(starting_directory).__name__}")

def file_dialog(
        file_mode: FileMode = FileMode.ANY_FILE,
        file_filter: str | None=None,
        starting_directory: Path | str | None=None
) -> Path | list[Path] | None:
    """
    Open a Maya fileDialog2 to get a file path from user.
    Args:
        file_mode: int value.
        file_filter: defaults to 'Json Files (*.json);;All Files (*.*)'
        starting_directory: optional starting directory when opening dialog.

    Returns:
        file path
    """
    if file_filter is None:
        file_filter = 'Json Files (*.json);;All Files (*.*)'

    LOGGER.info(f"{starting_directory=} (raw)")
    starting_directory = normalize_starting_directory(starting_directory)
    LOGGER.info(f"{starting_directory=} (normalized)")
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
