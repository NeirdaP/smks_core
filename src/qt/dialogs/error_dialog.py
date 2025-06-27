from smks_core.src.qt.colors.enums import NiceQColor
from smks_core.src.qt.dialogs.rounded_info_dialog import (
    RoundedInfoDialog)
from smks_core.src.qt.styles.utils import get_style


class ErrorDialog(RoundedInfoDialog):
    """Error Dialog."""
    def __init__(self, exception: Exception, center=False, parent=None):
        super().__init__(message=str(exception), center=center, parent=parent)
        self.title_label.setText(type(exception).__name__)
        self.title_label.setStyleSheet(get_style(q_class='QLabel',
                                                 text_color=self.outline_color,
                                                 font=self.font))

    @property
    def outline_color(self):
        return NiceQColor.RED

    @property
    def buttons(self):
        return [self.yes_button]
