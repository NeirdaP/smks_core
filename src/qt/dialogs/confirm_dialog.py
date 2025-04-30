from smks_core.src.qt.colors.enums import StyleColor
from smks_core.src.qt.dialogs.abstract_confirm_dialog import (
    AbstractConfirmDialog)


class ConfirmDialog(AbstractConfirmDialog):
    """Confirm Dialog."""
    def __init__(self, message=None, center=False, parent=None):
        super().__init__(message, center=center, parent=parent)
        self._buttons_layout.addWidget(self._reject_button)

    @property
    def outline_color(self):
        return StyleColor.LIGHT_BLUE
