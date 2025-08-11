# Qtpy
from qtpy.QtWidgets import QLabel

# Core - Qt
from smks_core.src.qt.styles.enums import CssColorStyle
from smks_core.src.qt.styles.style_mixin import StyleMixin


class SmartLabel(StyleMixin, QLabel):
    _TEXT_COLOR = CssColorStyle.TEXT
    _MARKED_TEXT_COLOR = CssColorStyle.TEXT_MARKED
    def __init__(self, text: str=None, parent=None):
        super().__init__(text=text, parent=parent)
        self.update_style()

    @property
    def _widget_type(self):
        return 'QLabel'
