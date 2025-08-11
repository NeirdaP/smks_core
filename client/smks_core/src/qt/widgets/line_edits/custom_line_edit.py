# Qtpy
from qtpy.QtCore import QEvent, Signal
from qtpy.QtWidgets import QLineEdit

# Core - Logging
from smks_core.src.logging.singletons import LOGGER

# Core - File Paths
from smks_core.src.python.file_paths.checks import check_file_exists

# Core - Qt
from smks_core.src.qt.utils import CustomPalette

# Maya Tools - Palette Utils
from maya_tools.src.lib.py_tools.features.path_manager.palette_utils import (
    get_color_from_path)


class CustomLineEdit(QLineEdit):
    """
    Custom Line Edit that changes color depending on its text value.
    Turns Green when text value is an existing file path and Red otherwise.
    """
    path_valid_changed = Signal(bool)

    def __init__(self, text=None, parent=None):
        """Constructor."""
        super().__init__(text=text, parent=parent)
        self.textChanged.connect(self._update_palette)
        self._update_palette()

    # region Public Methods
    def changeEvent(self, event):
        """Set Disabled Override."""
        super().changeEvent(event)
        if event.type() == QEvent.Type.EnabledChange:
            LOGGER.debug('EnabledChange detected!')
            self._update_palette()
            self.setReadOnly(not self.isEnabled())
        else:
            LOGGER.debug(f'event type: {event.type()}')

    def setText(self, text):
        super().setText(text)
        self._update_palette()

    def is_path_valid(self):
        return check_file_exists(self.text())
    # endregion

    # region Private Methods
    def _get_palette(self, exists):
        color = get_color_from_path(exists, self.isEnabled())
        return CustomPalette(color).get()

    def _update_palette(self):
        LOGGER.debug('Updating palette...')
        exists = check_file_exists(self.text())
        self.path_valid_changed.emit(exists)
        self.setPalette(self._get_palette(exists))
    # endregion
