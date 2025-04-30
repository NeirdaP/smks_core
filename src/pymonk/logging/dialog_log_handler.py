import logging

from smks_core.src.pymonk.core.exceptions.views import MissingDialogError
from smks_core.src.pymonk.views.dialogs.progress_overview_dialog import \
    ProgressOverviewDialog


class DialogLogHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self._dialog = None

    @property
    def dialog(self):
        if self._dialog is None:
            raise MissingDialogError("Please set a dialog first using the "
                                     "DialogLogHandler.set_dialog method.")
        return self._dialog

    def set_dialog(self, dialog: ProgressOverviewDialog):
        self._dialog = dialog

    def emit(self, record):
        try:
            msg = self.format(record)
            self.dialog.append_log(msg, record.levelname)
        except Exception:
            self.handleError(record)
