from pathlib import Path

from smks_core.src.pipe.utils import get_existing_skin_file_path_from_user
from smks_core.src.python.observer_pattern import connect_signals_to_slots

from smks_core.src.qt.blocks.file_path_widget._model import _FilePathModel
from smks_core.src.qt.blocks.file_path_widget._view import _FilePathWidget


class _FilePathController:
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def __init__(self, model: _FilePathModel, view: _FilePathWidget):
        self._model = model
        self._view = view

        self._signals_to_slots = {
            view.reset_clicked: self._reset_file_path_to_default,
            view.browse_clicked: self._browse,
            view.file_path_changed: self._model.set_file_path}
        connect_signals_to_slots(self._signals_to_slots)

    def _reset_file_path_to_default(self):
        default_file_path = self._model.default_file_path
        self._set_file_path(default_file_path)

    def _browse(self):
        """Browse directory to return a skin data file path"""
        user_skin_file_path = get_existing_skin_file_path_from_user(
                self._model.default_dirname)
        self._set_file_path(user_skin_file_path)

    def _set_file_path(self, file_path: Path):
        self._model.set_file_path(file_path)  # update model
        self._view.set_file_path(file_path)  # update view
