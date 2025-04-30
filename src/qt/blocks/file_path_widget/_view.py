from pathlib import Path

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel

from smks_core.src.python.object_types import check_type
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.line_edits.custom_line_edit import CustomLineEdit


class _FilePathWidget(QWidget):
    """File Path Holder Widget."""
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)

    def __init__(self, label='File Path', parent=None):
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # File Path Elements --------------------------------------------------
        path_layout = QVBoxLayout()
        path_layout.setContentsMargins(0, 0, 0, 0)
        if label:
            check_type(label, str, 'label')
            path_layout.addWidget(QLabel(label))

        self._file_path_line = CustomLineEdit()
        if label:
            self._file_path_line.setToolTip(label)
        self._file_path_line.textChanged.connect(self.file_path_changed.emit)

        path_layout.addWidget(self._file_path_line)

        buttons_placer_layout = QVBoxLayout()
        buttons_placer_layout.addStretch()

        buttons_layout = QHBoxLayout()

        reset_button = SmartButton(icon='reset_attributes')
        reset_button.clicked.connect(self.reset_clicked.emit)

        browse_button = SmartButton(icon='browse')
        browse_button.clicked.connect(self.browse_clicked.emit)

        buttons_layout.addWidget(reset_button)
        buttons_layout.addWidget(browse_button)

        buttons_placer_layout.addLayout(buttons_layout)

        main_layout.addLayout(path_layout)
        main_layout.addLayout(buttons_placer_layout)

        self.setLayout(main_layout)

    def set_file_path(self, path: Path):
        self._file_path_line.setText(str(path))

    def get_file_path(self):
        return self._view.text()
