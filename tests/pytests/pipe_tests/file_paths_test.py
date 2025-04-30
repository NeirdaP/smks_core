import os
from pathlib import Path

from smks_core.src.pipe.config import DataType, DataTypesExtension
from smks_core.src.pipe.directories import get_asset_structure_directory
from smks_core.src.pipe.file_paths import (increment_file_path,
                                           get_incremented_file_path)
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


def test_increment_file_path(asset_data_directory):
    """
    'apple123banana45cherry6'
    ['apple', 123, 'banana', 45, 'cherry', 6]
    Args:
        asset_data_directory:

    Returns:

    """
    test_version = '000'
    expected_version = '001'
    # prefix = 'apple'
    prefix = ''
    # suffix = 'banana_cherry.ext'
    suffix = '.ext'
    test_file_name = os.path.normpath(f'{prefix}{test_version}{suffix}')
    expected_file_name = os.path.normpath(f'{prefix}{expected_version}{suffix}')

    test_file_path = os.path.join(asset_data_directory, test_file_name)
    expected_file_path = os.path.join(asset_data_directory, expected_file_name)

    incremented_file_path = increment_file_path(test_file_path)
    incremented_file_path = os.path.normpath(incremented_file_path)

    print(test_file_path)
    print(incremented_file_path)
    print(expected_file_path)

    assert incremented_file_path == expected_file_path, (
        f'Expected: {expected_file_path}, got: {incremented_file_path}.')


def test_get_incremented_file_path(asset_data_directory):
    directory_path = r'C:\Users\simon.reynaud\Documents\Rig\skin\pCube1'
    file_suffix = 'rebuild_backup'
    ext = 'json'
    result = get_incremented_file_path(directory_path, ext,
                                     file_suffix=file_suffix)
    expected_file_path = Path(f'{directory_path}',
                              f'017_{file_suffix}.{ext}')
    assert result == expected_file_path, (
        f'Expected: {expected_file_path}, got: {result}.')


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