# Standard Libraries
from pathlib import Path
from typing import NamedTuple


# Pipe
from .pipe import (retrieve_task_type_from_pipe,
                   get_initialized_pipe_directory, resolve_pipe_directory,
                   retrieve_root_data_directory_from_pipe)
from .pipe.enums import TaskType, DataType
from .pipe.exceptions import InvalidDirectoryError
from .pipe.path_utils import (_validate_root_data_directory,
                              get_task_skin_file_path)

# Core - Utils
from .smks_utils.files import get_latest_file_path_from_directory
from .smks_utils.python import check_type

# Core - Maya - Core
from .maya.core.file_utils import get_scene_full_path

# Core - Pymel - Core
from .pymel.core.utils import (import_skin_weights_from_file,
                                            export_skin_weights_to_file)

# Core - Maya - Ui
from .maya.ui.dialogs import file_dialog
from .maya.ui.enums import FileMode




def transfer_skin(source_geometry, dest_geometry, remap='.*;$1_glm'):
    """
    Transfer skin weights from source_geometry to dest_geometry
    Args:
        source_geometry: maya geometry deformed by a skinCluster
        dest_geometry: maya geometry that already has a skinCluster on it
        remap:
    """
    task_name = retrieve_task_type_from_pipe()
    asset_data_directory = retrieve_root_data_directory_from_pipe()
    skin_export_path = get_task_skin_file_path(asset_data_directory, task_name,
                                               source_geometry)
    export_skin_weights_to_file(source_geometry, skin_export_path)

    if remap:
        # TODO - Implement
        raise NotImplementedError('Please implement a function to convert '
                                  'remap regex into a proper remap_dict to '
                                  'be passed to '
                                  'import_skin_weights_from_file function.')

    import_skin_weights_from_file(dest_geometry, skin_export_path)


def get_latest_data_file_path(data_type: NamedTuple,
                              asset_data_directory: Path,
                              task_type: TaskType):
    check_type(asset_data_directory, Path, 'asset_data_directory')
    directory = get_initialized_pipe_directory(asset_data_directory, task_type,
                                               data_type.name)
    return get_latest_file_path_from_directory(directory, data_type.ext)


def _validate_asset_data_directory(asset_data_directory: Path) -> Path:
    """
    Ensure asset_data_directory is valid:
    - exists
    - is a directory and not a file path
    - ends with PYMONK_DATA_DIR
    Args:
        asset_data_directory:

    Raises:
        InvalidAssetDataDirectoryError: if asset_data_directory is None.
    """
    if asset_data_directory is None:
        raise InvalidDirectoryError('Expected an asset data '
                                             'directory, got: '
                                             f'{asset_data_directory}.')

    asset_data_directory = Path(asset_data_directory)
    check_type(asset_data_directory, Path, 'directory_path')
    if not asset_data_directory.is_dir():
        raise ValueError(f'Expected an existing directory path, got: '
                         f'{asset_data_directory}')
    if not asset_data_directory.name == DataType.PYMONK_DATA_DIR.value:
        asset_data_directory = resolve_pipe_directory(asset_data_directory,
                                                      DataType.PYMONK_DATA_DIR)
    return asset_data_directory

def get_root_data_directory_from_user() -> Path:
    scene_path = get_scene_full_path()
    asset_data_directory = file_dialog(file_mode=FileMode.DIR_NAME,
                                       starting_directory=scene_path)
    return _validate_root_data_directory(asset_data_directory)


def compute_export_basename():
    import os
    import maya.cmds as cmds

    file_path = cmds.file(q=True, sn=True)
    if not file_path:
        asset_name = 'NewScene'
    else:
        asset_name = os.path.basename(file_path).split('.')[0]
    return asset_name


