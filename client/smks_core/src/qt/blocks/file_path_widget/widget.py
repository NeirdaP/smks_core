from pathlib import Path

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.blocks.file_path_widget._controller import (
    _FilePathController)
from smks_core.src.qt.blocks.file_path_widget._model import _FilePathModel
from smks_core.src.qt.blocks.file_path_widget._view import _FilePathWidget


# from smks_core.src.qt.blocks import _FilePathModel
# from smks_core.src.qt.blocks import _FilePathWidget
# from smks_core.src.qt.blocks import (
#     _FilePathController)


class FilePathWidget(QWidget):
    """Facade Widget that encapsulates the MVC pattern"""
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)

    def __init__(self, label=None, parent=None):
        super().__init__(parent=parent)
        self._model = _FilePathModel()

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self._view = _FilePathWidget(label, parent=self)
        connect_child_signals_to_parent_signals(self._view, self)

        main_layout.addWidget(self._view)

        self._controller = _FilePathController(self._model, self._view)

        self.setLayout(main_layout)

    def set_path(self, path: Path):
        self._model.set_default_file_path(path)
        self._model.set_file_path(path)
        self._view.set_file_path(path)

    def get_path(self) -> Path:
        return Path(self._view.get_file_path())
