from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.blocks.file_path_widget._model import _FilePathModel
from smks_core.src.qt.blocks.file_path_widget._view import _FilePathWidget
from smks_core.src.qt.blocks.file_path_widget._controller import (
    _FilePathController)


class _FilePathFacade(QWidget):
    """Facade Widget that encapsulates the MVC pattern"""
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)

    def __init__(self, label=None, parent=None):
        super().__init__(parent=parent)
        model = _FilePathModel()

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        widget = _FilePathWidget(label, parent=self)
        connect_child_signals_to_parent_signals(widget, self)

        main_layout.addWidget(widget)

        self._controller = _FilePathController(model, widget)

        self.setLayout(main_layout)
