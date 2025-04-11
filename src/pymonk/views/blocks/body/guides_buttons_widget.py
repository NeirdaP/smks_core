from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout

from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class GuidesButtonsWidget(QWidget):
    lock_guides_clicked = Signal()
    unlock_guides_clicked = Signal()
    print_guides_matrix_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        #
        # lock_icon = SmartIcon('lock', color='orange')
        # unlock_icon = SmartIcon('unlock', color='light green')
        #
        # print_guides_matrix_btn = SmartButton(
        #         self.print_icn, signal=self.print_guides_matrix_clicked)
        # lock_guides_btn = SmartButton(icon=lock_icon,
        #                               signal=self.lock_guides_clicked)
        # unlock_guides_btn = SmartButton(icon=unlock_icon,
        #                                 signal=self.unlock_guides_clicked)
        #
        # lock_layout = QHBoxLayout()
        #
        # lock_layout.addWidget(lock_guides_btn)
        # lock_layout.addWidget(unlock_guides_btn)
        #
        # print_layout = QHBoxLayout()
        # print_layout.addWidget(print_guides_matrix_btn)
        #
        # grid_layout = add_grid_layout([('Lock', lock_layout),
        #                                ('Print', print_layout)])
        # self.layout().addLayout(grid_layout)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        buttons = [(SmartIcon('lock', color='orange'),
                    self.lock_guides_clicked,
                    'Lock selected guides'),

                   (SmartIcon('unlock', color='lime'),
                    self.unlock_guides_clicked,
                    'Unlock selected guides'),

                   ('print', self.print_guides_matrix_clicked,
                    'Print guides matrix'),
        ]
        for icon, signal, tooltip in buttons:
            button = RoundButton(icon=icon, signal=signal)
            button.setToolTip(tooltip)
            main_layout.addWidget(button)

        main_layout.addStretch(1)

        self.setLayout(main_layout)

    def set_controller(self, ctrl):
        """TODO - Restore properly with Signal"""
        raise DeprecationWarning('Please use signals instead')
        super().set_controller(ctrl)

        settings = {
            # self.lock_guides_btn: ctrl.lock_selected_guides,
            self.unlock_guides_btn: unlock_selected_guides,
            self.print_guides_matrix_btn: print_guides_matrix_dict,
        }
        for widget, callback in settings.items():
            widget.subscribe(callback)


