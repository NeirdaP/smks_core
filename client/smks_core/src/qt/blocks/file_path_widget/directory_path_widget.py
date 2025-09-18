from smks_core.src.qt.blocks.file_path_widget._directory_controller import (
    _DirectoryPathController)
from smks_core.src.qt.blocks.file_path_widget._directory_line_edit import (
    DirectoryLineEdit)
from smks_core.src.qt.blocks.file_path_widget.path_widget import PathWidget


class DirectoryPathWidget(PathWidget):
    """Facade Widget that encapsulates the MVC pattern"""

    def __init__(self, label=None, parent=None):
        super().__init__(label=label, parent=parent)
        self._view._file_path_line = DirectoryLineEdit()
        self._view.init_line_edit(label)
        self._controller = _DirectoryPathController(self.model, self.view)
