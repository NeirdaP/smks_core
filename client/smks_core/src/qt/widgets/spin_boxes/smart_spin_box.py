# Standard Libraries
from typing import Optional

# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QSpinBox

# Core - Styles
from smks_core.src.qt.styles.enums import CssCorner
from smks_core.src.qt.styles.style_mixin import StyleMixin


class SmartSpinBox(StyleMixin, QSpinBox):

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        # self.setMaximumWidth(40)  # Adjust depending on font size
        self._marked: bool = False
        self.valueChanged.connect(self._handle_value_changed)
        self.update_style()

    @property
    def _widget_type(self):
        return 'QSpinBox'

    @property
    def _padding(self):
        return 0

    @property
    def _radius(self) -> Optional[CssCorner]:
        return 0

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.valueChanged

    def set_marked(self, marked: bool):
        super().set_marked(marked)
        self.lineEdit().clear()  # reset value

    def _handle_value_changed(self, value):
        super().set_marked(False)
