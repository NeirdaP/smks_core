from pathlib import Path

from smks_core.src.pipe.config import TaskType
from smks_core.src.pipe.directories import get_initialized_directory
from smks_core.src.python.file_paths.versionning import (
    get_latest_file_path_from_directory)
from smks_core.src.pymonk.core.data_types import (PymonkDataType,
                                                  ASSET_STRUCTURE_DATA_TYPE,
                                                  GUIDES_DATA_TYPE,
                                                  GUIDE_JOINTS_SHAPE_DATA_TYPE,
                                                  ANIMS_SHAPE_DATA_TYPE,
                                                  SKIN_DATA_TYPE)
from smks_core.src.python.object_types import check_type


def get_latest_data_file_path(data_type: PymonkDataType,
                              asset_data_directory: Path,
                              task_type: TaskType):
    check_type(asset_data_directory, Path, 'asset_data_directory')
    directory = get_initialized_directory(asset_data_directory, task_type,
                                          data_type.name)
    return get_latest_file_path_from_directory(directory, data_type.ext)


def get_asset_structure_latest_data_file_path(asset_data_directory: Path,
                                              task_type: TaskType):
    return get_latest_data_file_path(ASSET_STRUCTURE_DATA_TYPE,
                                     asset_data_directory, task_type)


def get_latest_guides_matrix_data_file_path(asset_data_directory: Path,
                                            task_type: TaskType):
    return get_latest_data_file_path(GUIDES_DATA_TYPE, asset_data_directory,
                                     task_type)


def get_latest_guide_joints_shape_data_file_path(asset_data_directory: Path,
                                                 task_type: TaskType):
    return get_latest_data_file_path(GUIDE_JOINTS_SHAPE_DATA_TYPE,
                                     asset_data_directory, task_type)


def get_latest_anims_shape_data_file_path(asset_data_directory: Path,
                                          task_type: TaskType):
    return get_latest_data_file_path(ANIMS_SHAPE_DATA_TYPE,
                                     asset_data_directory, task_type)


def get_latest_skin_data_file_path(asset_data_directory: Path,
                                   task_type: TaskType):
    return get_latest_data_file_path(SKIN_DATA_TYPE, asset_data_directory,
                                     task_type)
