from qtpy.QtCore import Signal
from qtpy.QtWidgets import QHBoxLayout

from smks_core.src.qt.blocks.layouts.utils import add_grid_layout
from smks_core.src.pymonk.views.blocks._abstract_buttons_widget import (
    AbstractButtonsWidget)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class GuidesButtonsWidget(AbstractButtonsWidget):
    lock_guides_clicked = Signal()
    unlock_guides_clicked = Signal()
    print_guides_matrix_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        lock_icon = SmartIcon('lock', color='orange')
        unlock_icon = SmartIcon('unlock', color='light green')

        print_guides_matrix_btn = SmartButton(
                self.print_icn, signal=self.print_guides_matrix_clicked)
        lock_guides_btn = SmartButton(icon=lock_icon,
                                      signal=self.lock_guides_clicked)
        unlock_guides_btn = SmartButton(icon=unlock_icon,
                                        signal=self.unlock_guides_clicked)

        lock_layout = QHBoxLayout()

        lock_layout.addWidget(lock_guides_btn)
        lock_layout.addWidget(unlock_guides_btn)

        print_layout = QHBoxLayout()
        print_layout.addWidget(print_guides_matrix_btn)

        grid_layout = add_grid_layout([('Lock', lock_layout),
                                       ('Print', print_layout)])
        self.layout().addLayout(grid_layout)

    def set_controller(self, ctrl):
        """TODO - Restore properly with Signal"""
        raise DeprecationWarning('Please use signals instead')
        super().set_controller(ctrl)

        settings = {
            # self.lock_guides_btn: ctrl.lock_selected_guides,
            self.unlock_guides_btn: ctrl.unlock_selected_guides,
            self.print_guides_matrix_btn: ctrl.print_guides_matrix_dict,
        }
        for widget, callback in settings.items():
            widget.subscribe(callback)
