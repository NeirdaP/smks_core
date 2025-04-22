from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.blocks.skin_export_widget._controller import (
    _SkinExportController)
from smks_core.src.qt.blocks.skin_export_widget._model import _SkinExportModel
from smks_core.src.qt.blocks.skin_export_widget._view import _SkinExportWidget


class SkinExportFacade(QWidget):
    
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._model = _SkinExportModel()
        self._view = _SkinExportWidget(parent=self)
        self._controller = _SkinExportController(self._model, self._view)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self._view)
        self.setLayout(main_layout)
