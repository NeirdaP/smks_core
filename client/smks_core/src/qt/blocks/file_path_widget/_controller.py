from pathlib import Path

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.qt.observer_pattern import connect_signals_to_slots
from smks_core.src.qt.blocks.file_path_widget._model import _FilePathModel
from smks_core.src.qt.blocks.file_path_widget._view import _PathWidget


class _PathController:
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def __init__(self, model: _FilePathModel, view: _PathWidget):
        self._model = model
        self._view = view

        self._signals_to_slots = {
            view.reset_clicked: self._reset_file_path_to_default,
            view.browse_clicked: self._browse,
            view.file_path_changed: self._model.set_file_path}
        connect_signals_to_slots(self._signals_to_slots)

    @property
    def starting_directory(self) -> Path:
        try:
            return self._model.default_dirname
        except AttributeError as e:
            LOGGER.warning(f'Unable to get a starting directory: {e}')
            return Path()

    def _reset_file_path_to_default(self):
        default_file_path = self._model.default_file_path
        self._set_file_path(default_file_path)

    def _browse(self):
        """Browse directory to return a file path"""
        raise NotImplementedError('Please override this method.')

    def _set_file_path(self, file_path: Path):
        self._model.set_file_path(file_path)  # update model
        self._view.set_file_path(file_path)  # update view
