from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.logging import LOGGER
from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.blocks.skin_export_widget._controller import (
    _SkinExportController)
from smks_core.src.qt.blocks.skin_export_widget._model import _SkinExportModel
from smks_core.src.qt.blocks.skin_export_widget._view import _SkinExportWidget
from smks_core.src.qt.signals import ItemChange


class SkinExportFacade(QWidget):
    """Facade Widget"""
    deformable_item_changed = Signal(ItemChange)
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)
    import_skin_from_path_clicked = Signal()
    export_skin_to_path_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._model = _SkinExportModel()
        self._view = _SkinExportWidget(parent=self)
        self._controller = _SkinExportController(self._model, self._view)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self._view)
        self.setLayout(main_layout)

        connect_child_signals_to_parent_signals(self._view, self)
        self._view.import_skin_from_path_clicked.connect(
                self._handle_import_skin_from_path)

    @staticmethod
    def _handle_import_skin_from_path():
        LOGGER.info('import_skin_from_path clicked')
