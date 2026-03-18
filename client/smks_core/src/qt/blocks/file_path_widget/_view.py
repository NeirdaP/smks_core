# Standard Libraries
from pathlib import Path

# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel

# Core - Utils
from smks_core.src.smks_utils.python import check_type

# Qt
from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton


class _PathWidget(QWidget):
    """File Path Holder Widget."""
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)

    def __init__(self, label='File Path', parent=None):
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # File Path Elements --------------------------------------------------
        self._path_layout = QVBoxLayout()
        self.path_layout.setContentsMargins(0, 0, 0, 0)
        if label:
            check_type(label, str, 'label')
            self.path_layout.addWidget(QLabel(label))

        # self._file_path_line = FileLineEdit()
        self._file_path_line = None

        buttons_placer_layout = QVBoxLayout()
        buttons_placer_layout.addStretch()

        buttons_layout = QHBoxLayout()

        reset_button = RoundButton(icon='reset_attributes')
        reset_button.clicked.connect(self.reset_clicked.emit)

        browse_button = RoundButton(icon='browse')
        browse_button.clicked.connect(self.browse_clicked.emit)

        buttons_layout.addWidget(reset_button)
        buttons_layout.addWidget(browse_button)

        buttons_placer_layout.addLayout(buttons_layout)

        main_layout.addLayout(self.path_layout)
        main_layout.addLayout(buttons_placer_layout)

        self.setLayout(main_layout)

    @property
    def path_layout(self):
        return self._path_layout

    @property
    def file_path_line(self):
        return self._file_path_line

    def init_line_edit(self, label):
        if label:
            self.file_path_line.setToolTip(label)
        self.file_path_line.textChanged.connect(self.file_path_changed.emit)
        self.path_layout.addWidget(self._file_path_line)

    def set_file_path(self, path: Path):
        self.file_path_line.setText(str(path))

    def get_file_path(self):
        return self._view.text()

    def __repr__(self):
        return f'{self.__class__.__name__}'
