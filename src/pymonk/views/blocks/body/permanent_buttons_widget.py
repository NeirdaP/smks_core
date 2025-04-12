from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class PermanentButtonsWidget(QWidget):
    lock_guides_clicked = Signal()
    unlock_guides_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        buttons = [(SmartIcon('lock', color='orange'),
                    self.lock_guides_clicked,
                    'Lock selected guides'),

                   (SmartIcon('unlock', color='lime'),
                    self.unlock_guides_clicked,
                    'Unlock selected guides'),
        ]
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)
