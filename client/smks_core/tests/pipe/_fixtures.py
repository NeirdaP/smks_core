import pytest

from smks_core.src.python.file_paths.getters import get_user_directory


@pytest.fixture(scope='function')
def asset_data_directory():
    return get_user_directory()


# @pytest.fixture(scope='function')
# def asset_data_directory():
#     return os.path.join('C:', os.path.sep)
