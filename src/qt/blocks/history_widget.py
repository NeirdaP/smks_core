from qtpy.QtWidgets import QWidget, QHBoxLayout
from qtpy.QtCore import Signal

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class HistoryWidget(QWidget):
    reveal_history_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        reveal_history_btn = SmartButton(icon=SmartIcon('reveal_history'))
        reveal_history_btn.clicked.connect(self.reveal_history_clicked.emit)
        main_layout.addWidget(reveal_history_btn)

        self.setLayout(main_layout)
