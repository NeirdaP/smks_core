# ─────────────────────────────────────────────────────────────
# Standard library
import pytest

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.smks_utils.files import get_user_directory


@pytest.fixture(scope='function')
def asset_data_directory():
    return get_user_directory()


# @pytest.fixture(scope='function')
# def asset_data_directory():
#     return os.path.join('C:', os.path.sep)
