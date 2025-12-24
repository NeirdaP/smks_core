# ─────────────────────────────────────────────────────────────
# Standard library
from pathlib import Path


# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.pipe.enums import TaskType, DataType, DataTypesExtension
from smks_core.src.pipe.api import (retrieve_task_data_directory,
                                    retrieve_asset_structure_directory)
from smks_core.src.pipe.kabaret.api import (
    retrieve_kabaret_asset_task_data_directory)

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.pipe._config import TASK_NAME, DATA_TYPE
from smks_core.tests.pipe._fixtures import asset_data_directory


def test_get_task_data_directory(asset_data_directory):
    task_name = TaskType.RIG
    task_data_directory = retrieve_task_data_directory(asset_data_directory,
                                                       task_name)
    expected = Path(asset_data_directory, task_name.value)
    assert task_data_directory == expected, (f'Expected {expected}, got: '
                                             f'{task_data_directory}.')


def test_get_typed_data_directory(asset_data_directory):
    typed_data_directory = retrieve_kabaret_asset_task_data_directory(asset_data_directory,
                                                                      TASK_NAME, DATA_TYPE)
    expected = Path(asset_data_directory, TASK_NAME.value, DATA_TYPE.value)
    assert typed_data_directory == expected, (f'Expected {expected}, got: '
                                              f'{typed_data_directory}.')


def test_get_asset_structure_default_directory(asset_data_directory):
    asset_structure_directory = retrieve_asset_structure_directory(
        asset_data_directory, TASK_NAME)

    data_type = DataType.ASSET_STRUCTURE.value
    ext = DataTypesExtension.ASSET_STRUCTURE
    expected = Path(asset_data_directory, TASK_NAME.value, data_type)

    assert asset_structure_directory == expected, (
        f'Expected {expected}, got: {asset_structure_directory}.')


def test_get_asset_structure_directory(asset_data_directory):
    data_type = DataType.ASSET_STRUCTURE.value
    ext = 'json'
    file_name = f'asset_structure_001.{ext}'
    asset_structure_directory = retrieve_asset_structure_directory(
        asset_data_directory, TASK_NAME)
    expected = Path(asset_data_directory, TASK_NAME.value, data_type)
    assert asset_structure_directory == expected, (
        f'Expected {expected}, got: {asset_structure_directory}.')
