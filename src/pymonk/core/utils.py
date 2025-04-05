from pathlib import Path

from smks_core.src.logging import LOGGER
from smks_core.src.maya.ui.dialogs import get_file_path_from_user
from smks_core.src.maya.ui.enums import FileMode
from smks_core.src.pipe.config import DataTypesExtension
from smks_core.src.pipe.file_paths import get_incremented_file_path
from smks_core.src.pymonk.core.directories import (
    get_anims_shape_data_directory)
from smks_core.src.pymonk.core.exceptions.shapes import NoShapeDataError
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.anim_shape_data\
    import get_anims_shape_data
from smks_core.src.python.json_tools import write_json_file


def export_anims_shape(asset, auto: bool = False,
                       ext: str = DataTypesExtension.SHAPES) -> Path:
    """
    Export guide_joints shape data into a json file
    Args:
        asset:
        auto: if set to True, define an incremented file_path and export
        the custom anim shapes as a json file to this location.
        ext: file extension

    Returns: None
    """
    directory = get_anims_shape_data_directory(asset.data_directory,
                                               asset.task_name)
    if auto:
        file_path = get_incremented_file_path(directory, ext)
    else:
        file_path = get_file_path_from_user(FileMode.ANY_FILE, directory)
    LOGGER.info(f'file_path: {file_path}')

    # TODO - FIX
    shape_data = get_anims_shape_data(asset.root, recursive=True)

    if not shape_data:
        raise NoShapeDataError(f'No shape_data to write for {asset}. '
                               'File writing aborted.')
    if write_json_file(shape_data, file_path):
        return file_path
