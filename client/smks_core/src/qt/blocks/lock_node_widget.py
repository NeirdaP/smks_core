from qtpy.QtWidgets import QWidget, QHBoxLayout
from qtpy.QtCore import Signal

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class LockNodeWidget(QWidget):
    lock_selected_nodes_clicked = Signal()
    unlock_selected_nodes_clicked = Signal()
    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        for signal, icon_name, icon_color in (
                [self.lock_selected_nodes_clicked, 'lock', 'red'],
                [self.unlock_selected_nodes_clicked, 'unlock', 'light green']):
            button = SmartButton(icon=SmartIcon(icon_name, color=icon_color))
            button.clicked.connect(signal.emit)
            main_layout.addWidget(button)

        self.setLayout(main_layout)
