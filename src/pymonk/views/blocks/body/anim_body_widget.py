from qtpy.QtCore import Signal
from qtpy.QtWidgets import QHBoxLayout

from smks_core.src.pymonk.views.widgets.pymonk_base_main_maya_widget import (
    PymonkBaseMayaWidget)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class AnimBodyWidget(PymonkBaseMayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'anim_tools_view'
    icon_name = 'anim'

    # Signals
    select_all_anims_clicked = Signal()
    flip_selected_anims_clicked = Signal()
    mirror_selected_anims_clicked = Signal()
    reset_selected_anims_clicked = Signal()

    def __init__(self):
        super().__init__()

        main_layout = QHBoxLayout()
        self.select_all_btn = SmartButton('select')
        self.select_all_btn.clicked.connect(self.select_all_anims_clicked.emit)

        self.flip_selected_btn = SmartButton('flip')
        self.flip_selected_btn.clicked.connect(
                self.flip_selected_anims_clicked.emit)

        self.mirror_selected_btn = SmartButton('mirror')
        self.mirror_selected_btn.clicked.connect(
                self.mirror_selected_anims_clicked.emit)

        self.reset_selected_btn = SmartButton('reset')
        self.reset_selected_btn.clicked.connect(
                self.reset_selected_anims_clicked.emit)

        main_layout.addWidget(self.select_all_btn)
        main_layout.addWidget(self.flip_selected_btn)
        main_layout.addLayout(self.mirror_direction_radio_button_layout)
        main_layout.addWidget(self.mirror_selected_btn)
        main_layout.addWidget(self.reset_selected_btn)

        self.setLayout(main_layout)
