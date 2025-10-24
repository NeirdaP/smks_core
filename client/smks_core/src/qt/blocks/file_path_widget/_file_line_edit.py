from smks_core.src.smks_utils.files import check_file_exists
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.qt.widgets.line_edits.custom_line_edit import CustomLineEdit


class FileLineEdit(CustomLineEdit):
    def _update_palette(self):
        LOGGER.debug('Updating palette...')
        exists = check_file_exists(self.text())
        self.path_valid_changed.emit(exists)
        self.setPalette(self._get_palette(exists))
