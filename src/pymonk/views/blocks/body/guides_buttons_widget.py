from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton


class GuidesButtonsWidget(QWidget):
    print_guides_matrix_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        buttons = [('print', self.print_guides_matrix_clicked,
                    'Print guides matrix'),
        ]
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)
