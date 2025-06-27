from smks_core.src.qt.colors.enums import StyleColor
from smks_core.src.qt.dialogs.rounded_info_dialog import RoundedInfoDialog
from smks_core.src.qt.widgets.buttons.default_buttons import (YesButton,
                                                              NoButton)


class RoundedChoiceDialog(RoundedInfoDialog):
    """Confirm Dialog."""
    def __init__(self, message=None, center=False, parent=None):
        super().__init__(message, center=center, parent=parent)

    @property
    def outline_color(self):
        return StyleColor.LIGHT_BLUE

    @property
    def yes_button(self):
        return YesButton(callback=self.accept, parent=self)

    @property
    def no_button(self):
        return NoButton(callback=self.reject, parent=self)

    @property
    def buttons(self):
        return [self.yes_button, self.no_button]
