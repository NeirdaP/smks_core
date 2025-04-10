import logging

from smks_core.src.pymonk.logging.dialog_log_handler import DialogLogHandler
from smks_core.src.pymonk.views.dialogs.progress_overview_dialog import (
    ProgressOverviewDialog)


class _PymonkLoggingManager:

    def __init__(self):
        # Create a logger and attach the handler
        self._handler = DialogLogHandler()
        self._handler.setLevel(logging.DEBUG)

        self._logger = logging.getLogger(__name__)
        self._logger.setLevel(logging.DEBUG)
        self._logger.addHandler(self._handler)

    @property
    def logger(self):
        return self._logger

    def set_dialog(self, dialog: ProgressOverviewDialog):
        self._handler.set_dialog(dialog)
