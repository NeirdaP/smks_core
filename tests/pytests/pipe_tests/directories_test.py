import os
from pathlib import Path

from smks_core.src.pipe.config import DataType, TaskType
from smks_core.src.pipe.directories import (get_task_data_directory,
                                            get_typed_data_directory,
                                            get_asset_structure_directory)
from smks_core.src.pipe.file_paths import get_item_skin_file_path_from_root
from smks_core.tests.pytests.pipe_tests.config import (TASK_NAME, DATA_TYPE,
                                                       ITEM, EXT)
from ._fixtures import asset_data_directory


def test_get_task_data_directory(asset_data_directory):
    task_name = TaskType.RIG
    task_data_directory = get_task_data_directory(asset_data_directory,
                                                  task_name)
    expected = Path(asset_data_directory, task_name.value)
    assert task_data_directory == expected, (f'Expected {expected}, got: '
                                             f'{task_data_directory}.')


def test_get_typed_data_directory(asset_data_directory):
    typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                    TASK_NAME, DATA_TYPE)
    expected = os.path.join(asset_data_directory, TASK_NAME, DATA_TYPE)
    assert typed_data_directory == expected, (f'Expected {expected}, got: '
                                              f'{typed_data_directory}.')


def test_get_item_skin_file_path_from_root(asset_data_directory):

    file_name = f'001.{EXT}'
    typed_data_directory = get_typed_data_directory(asset_data_directory,
                                                    TASK_NAME, DATA_TYPE)
    item_skin_file_path = get_item_skin_file_path_from_root(
        typed_data_directory, ITEM, ext=EXT)
    expected = Path(asset_data_directory, TASK_NAME, DATA_TYPE, ITEM,
                    file_name)
    assert item_skin_file_path == expected, (f'Expected {expected}, got: '
                                              f'{item_skin_file_path}.')


def test_get_asset_structure_directory(asset_data_directory):
    data_type = DataType.ASSET_STRUCTURE
    ext = 'json'
    file_name = f'asset_structure_001.{ext}'
    asset_structure_directory = get_asset_structure_directory(
        asset_data_directory, TASK_NAME)
    expected = os.path.join(asset_data_directory, TASK_NAME, data_type)
    assert asset_structure_directory == expected, (
        f'Expected {expected}, got: {asset_structure_directory}.')
