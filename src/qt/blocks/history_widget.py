from PySide2.QtWidgets import QWidget, QHBoxLayout

from smks_core.src.maya.history import make_interesting
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class HistoryWidget(QWidget):
    def __init__(self, *args, **kwargs):
        """Constructor."""
        super().__init__(*args, **kwargs)
        self.setLayout(QHBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().addWidget(SmartButton(self._reveal_history,
                                            icon=SmartIcon('reveal_history')))

    @show_error_dialog
    def _reveal_history(self):
        make_interesting()
