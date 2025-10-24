from smks_core.src.smks_utils.files import check_directory_exists
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.qt.widgets.line_edits.custom_line_edit import CustomLineEdit


class DirectoryLineEdit(CustomLineEdit):
    def _update_palette(self):
        LOGGER.debug('Updating palette...')
        exists = check_directory_exists(self.text())
        self.path_valid_changed.emit(exists)
        self.setPalette(self._get_palette(exists))
