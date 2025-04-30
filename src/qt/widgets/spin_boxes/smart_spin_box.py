from qtpy.QtCore import Signal
from qtpy.QtWidgets import QSpinBox

from smks_core.src.qt.styles.style_mixin import StyleMixin


class SmartSpinBox(StyleMixin, QSpinBox):
    _WIDGET_TYPE = 'QSpinBox'
    _PADDING = None

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        # self.setMaximumWidth(40)  # Adjust depending on font size
        self._marked: bool = False
        self.valueChanged.connect(self._handle_value_changed)

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.valueChanged

    def set_marked(self, marked: bool):
        super().set_marked(marked)
        self.lineEdit().clear()  # reset value

    def _handle_value_changed(self, value):
        super().set_marked(False)
