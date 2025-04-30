from smks_core.src.qt.colors.enums import StyleColor
from smks_core.src.qt.dialogs.abstract_confirm_dialog import (
    AbstractConfirmDialog)


class WarningDialog(AbstractConfirmDialog):
    """Warning Dialog."""
    @property
    def outline_color(self):
        return StyleColor.LIGHT_YELLOW
