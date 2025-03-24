from qtpy.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel

from smks_core.src.python.object_types import check_type
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.widgets.line_edits.custom_line_edit import (
    CustomLineEdit)


class FilePathWidget(QWidget):
    """File Path Holder Widget."""

    def __init__(self, label='File Path', parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QHBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        # File Path Elements --------------------------------------------------
        path_layout = QVBoxLayout()
        path_layout.setContentsMargins(0, 0, 0, 0)
        if label:
            check_type(label, str, 'label')
            path_layout.addWidget(QLabel(label))

        self.file_path_line = CustomLineEdit()
        if label:
            self.file_path_line.setToolTip(label)
        path_layout.addWidget(self.file_path_line)

        self.layout().addLayout(path_layout)

        buttons_placer_layout = QVBoxLayout()
        buttons_placer_layout.addStretch()

        buttons_layout = QHBoxLayout()
        buttons_placer_layout.addLayout(buttons_layout)

        reset_icon = SmartIcon('reset_attributes')
        browse_icon = SmartIcon('browse')

        self.reset_button = SmartButton(icon=reset_icon)
        self.browse_button = SmartButton(icon=browse_icon)

        buttons_layout.addWidget(self.reset_button)
        buttons_layout.addWidget(self.browse_button)

        self.layout().addLayout(buttons_placer_layout)

        self._item = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def controller(self):
        return self._controller

    @property
    def item(self):
        return self.controller.item

    @property
    def scene_type(self):
        return self.controller.scene_type

    @property
    def version(self):
        return self.controller.version

    @property
    def default_file_path(self):
        return self.controller.default_file_path

    @property
    def user_file_path(self):
        return self.controller.user_file_path

    @property
    def file_path(self):
        return self.file_path_line.text()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _reset(self):
        """
        Restore default file path
        """
        return self.controller.reset()

    def _browse(self):
        """
        Browse directory
        """
        return self.controller.browse()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_file_path(self, text):
        self.file_path_line.setText(text)

    def set_controller(self, controller):
        """TODO - Use Signals instead"""
        if self.controller:
            raise RuntimeError(f'{self} already has a controller: '
                               f'{self.controller}')
        self._controller = controller

        self.file_path_line.set_controller(controller)
        self.reset_button.subscribe(self._reset)
        self.browse_button.subscribe(self._browse)
