# ─────────────────────────────────────────────────────────────
# Standard library
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.pipe.kabaret.api import (
    retrieve_kabaret_asset_task_data_directory)
from smks_core.src.pipe.path_utils import get_item_skin_file_path_from_root

# ─────────────────────────────────────────────────────────────
# Test fixtures
from ._config import EXT, TASK_NAME, DATA_TYPE, ITEM
from ._fixtures import asset_data_directory


def test_get_item_skin_file_path_from_root(asset_data_directory):

    file_name = f'001.{EXT}'
    typed_data_directory = retrieve_kabaret_asset_task_data_directory(asset_data_directory,
                                                                      TASK_NAME, DATA_TYPE)
    item_skin_file_path = get_item_skin_file_path_from_root(
        typed_data_directory, ITEM, ext=EXT)
    expected = Path(asset_data_directory, TASK_NAME.value, DATA_TYPE.value,
                    ITEM, file_name)
    assert item_skin_file_path == expected, (f'Expected {expected}, got: '
                                              f'{item_skin_file_path}.')
