from smks_core.src.qt.blocks.file_path_widget._controller import (
    _PathController)
from smks_core.src.user_utils import get_existing_skin_file_path_from_user


class _FilePathController(_PathController):
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def _browse(self):
        """Browse directory to return a skin data file path"""
        user_skin_file_path = get_existing_skin_file_path_from_user(
                self.starting_directory)
        self._set_file_path(user_skin_file_path)
