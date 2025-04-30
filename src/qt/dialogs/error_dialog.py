from smks_core.src.qt.colors.enums import NiceQColor
from smks_core.src.qt.dialogs.abstract_confirm_dialog import (
    AbstractConfirmDialog)
from smks_core.src.qt.styles.utils import get_style


class ErrorDialog(AbstractConfirmDialog):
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
