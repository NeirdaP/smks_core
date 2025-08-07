from smks_core.src.qt.colors.enums import StyleColor
from smks_core.src.qt.dialogs.rounded_info_dialog import (
    RoundedInfoDialog)


class WarningDialog(RoundedInfoDialog):
    """Warning Dialog."""
    @property
    def outline_color(self):
        return StyleColor.LIGHT_YELLOW
