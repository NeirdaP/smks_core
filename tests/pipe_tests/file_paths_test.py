import os
from smks_core.pipe.directories import get_asset_structure_directory
from smks_core.pipe.config import DataTypes, DataTypesExtensions
from smks_core.tests.pipe_tests import TASK_NAME


def test_get_asset_structure_default_directory(asset_data_directory):
    asset_structure_directory = get_asset_structure_directory(
        asset_data_directory, TASK_NAME)

    data_type = DataTypes.ASSET_STRUCTURE
    ext = DataTypesExtensions.ASSET_STRUCTURE
    file_name = f'asset_structure_001.{ext}'
    expected = os.path.join(asset_data_directory, TASK_NAME, data_type,
                            file_name)

    assert asset_structure_directory == expected, (
        f'Expected {expected}, got: {asset_structure_directory}.')
