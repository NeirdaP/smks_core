import os
from smks_core.pipe.directories import get_asset_structure_directory
from smks_core.pipe.config import DataType, DataTypesExtension
from smks_core.tests.pytests.pipe_tests.config import TASK_NAME
from ._fixtures import asset_data_directory


def test_get_asset_structure_default_directory(asset_data_directory):
    asset_structure_directory = get_asset_structure_directory(
        asset_data_directory, TASK_NAME)

    data_type = DataType.ASSET_STRUCTURE
    ext = DataTypesExtension.ASSET_STRUCTURE
    expected = os.path.join(asset_data_directory, TASK_NAME, data_type)

    assert asset_structure_directory == expected, (
        f'Expected {expected}, got: {asset_structure_directory}.')



# def test_get_asset_structure_default_directory(asset_data_directory):
#     asset_structure_directory = get_asset_structure_directory(
#         asset_data_directory, TASK_NAME)
#
#     data_type = DataType.ASSET_STRUCTURE
#     ext = DataTypesExtension.ASSET_STRUCTURE
#     file_name = f'asset_structure_001.{ext}'
#     expected = os.path.join(asset_data_directory, TASK_NAME, data_type,
#                             file_name)
#
#     assert asset_structure_directory == expected, (
#         f'Expected {expected}, got: {asset_structure_directory}.')