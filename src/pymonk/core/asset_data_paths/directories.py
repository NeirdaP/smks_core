from smks_core.src.pipe.config import TaskType
from smks_core.src.pipe.directories import get_initialized_directory

from smks_core.src.pymonk.core.data_types import (ASSET_STRUCTURE_DATA_TYPE,
                                                  GUIDES_DATA_TYPE,
                                                  GUIDE_JOINTS_SHAPE_DATA_TYPE,
                                                  ANIMS_SHAPE_DATA_TYPE,
                                                  SKIN_DATA_TYPE)


def get_asset_structure_data_directory(asset_data_directory,
                                       task_name):
    if not asset_data_directory:
        raise ValueError(f'asset_data_directory: {asset_data_directory}')
    if not task_name:
        raise ValueError(f'task_name: {task_name}')

    return get_initialized_directory(asset_data_directory, task_name,
                                     ASSET_STRUCTURE_DATA_TYPE.name)


def get_guides_matrix_data_directory(asset_data_directory,
                                     task_name):
    return get_initialized_directory(asset_data_directory, task_name,
                                     GUIDES_DATA_TYPE.name)


def get_guide_joints_shape_data_directory(asset_data_directory,
                                          task_name):
    return get_initialized_directory(asset_data_directory, task_name,
                                     GUIDE_JOINTS_SHAPE_DATA_TYPE.name)


def get_anims_shape_data_directory(asset_data_directory, task_name):
    return get_initialized_directory(
            asset_data_directory, task_name, ANIMS_SHAPE_DATA_TYPE.name)


def get_skin_data_file_directory(asset_data_directory, task_name: TaskType):
    return get_initialized_directory(asset_data_directory, task_name,
                                     SKIN_DATA_TYPE.name)
