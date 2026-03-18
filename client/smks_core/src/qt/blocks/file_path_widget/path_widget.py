from pathlib import Path

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.observer_pattern import (
    connect_child_signals_to_parent_signals)

from smks_core.src.qt.blocks.file_path_widget._model import _FilePathModel
from smks_core.src.qt.blocks.file_path_widget._view import _PathWidget


class PathWidget(QWidget):
    """Facade Widget that encapsulates the MVC pattern"""
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)

    def __init__(self, label=None, parent=None):
        super().__init__(parent=parent)
        self._model = _FilePathModel()

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self._view = _PathWidget(label, parent=self)
        connect_child_signals_to_parent_signals(self._view, self)

        main_layout.addWidget(self._view)

        self.setLayout(main_layout)

        self._file_path_line = None
        self._controller = None

    @property
    def file_path_line(self):
        return self._file_path_line

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    @property
    def controller(self):
        return self._controller

    def set_path(self, path: Path):
        self._model.set_default_file_path(path)
        self._model.set_file_path(path)
        self._view.set_file_path(path)

    def get_path(self) -> Path:
        return Path(self._view.get_file_path())

    def __repr__(self):
        return f'{self.__class__.__name__}'
