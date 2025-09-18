from smks_core.src.qt.blocks.file_path_widget._file_controller import \
    _FilePathController
from smks_core.src.qt.blocks.file_path_widget._file_line_edit import (
    FileLineEdit)
from smks_core.src.qt.blocks.file_path_widget.path_widget import PathWidget


class FilePathWidget(PathWidget):
    """Facade Widget that encapsulates the MVC pattern"""

    def __init__(self, label=None, parent=None):
        super().__init__(label=label, parent=parent)
        self.view._file_path_line = FileLineEdit()
        self.view.init_line_edit(label)

        self._controller = _FilePathController(self.model, self.view)
