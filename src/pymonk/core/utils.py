import os
from pathlib import Path

from smks_core.src.logging import LOGGER
from smks_core.src.maya.ui.dialogs import get_file_path_from_user
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.core.exceptions.shapes import NoShapeDataError

from smks_core.src.python.json_tools import write_json_file


def export_anims_shape(data_directory, shape_data, auto: bool = False,
                       ext: str = DataTypesExtension.SHAPES) -> Path:
    """
    Export guide_joints shape data into a json file
    Args:
        data_directory:
        shape_data:
        auto: if set to True, define an incremented file_path and export
        the custom anim shapes as a json file to this location.
        ext: file extension

    Returns: None
    """
    if not os.path.isdir(data_directory):
        raise NotADirectoryError(f'Expected data_directory, got: '
                                 f'{data_directory}. File writing aborted.')
    if not shape_data:
        raise NoShapeDataError(f'Expected shape_data, got: {shape_data}.'
                               'File writing aborted.')

    if auto:
        file_path = get_incremented_file_path(data_directory, ext)
    else:
        file_path = get_file_path_from_user(FileMode.ANY_FILE, data_directory)
    LOGGER.info(f'file_path: {file_path}')

    if write_json_file(shape_data, file_path):
        return file_path
