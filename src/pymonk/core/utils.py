from pathlib import Path

from smks_core.src.maya.ui.dialogs import get_any_file_path_from_user
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path


def get_shape_data_export_file_path(data_directory: Path, auto: bool):
    if not data_directory:
        raise NotADirectoryError(f'Expected data_directory, got: '
                                 f'{data_directory}. File writing '
                                 f'aborted.')
    if auto:
        file_path = get_incremented_file_path(data_directory,
                                              DataTypesExtension.SHAPES)
    else:
        file_path = get_any_file_path_from_user(data_directory)
    return file_path
