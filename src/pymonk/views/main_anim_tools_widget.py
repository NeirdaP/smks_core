from qtpy.QtWidgets import QCheckBox, QHBoxLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.pymonk.views.blocks.headers.pycoeur_header import (
    PycoeurHeader)

from smks_core.src.pymonk.views.widgets.pymonk_base_main_widget import (
    PymonkBaseMainWidget)
from smks_core.src.pymonk.views.blocks.footers.anim_tools_footer_widget import(
    AnimToolsFooterWidget)


class MainAnimToolsWidget(PymonkBaseMainWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'anim_tools_view'
    icon_name = 'anim'

    def __init__(self):
        super().__init__()
        # self.setWindowIcon(SmartIcon('pycoeur'))

        self.header = PycoeurHeader()
        # self.asset_edit_widget = AssetPickerWidget()

        self.hierarchy_check_box = QCheckBox('Hierarchy')
        self.hierarchy_check_box.setChecked(True)

        self.footer_widget = AnimToolsFooterWidget()

        buttons_layout = QHBoxLayout()
        self.select_all_btn = SmartButton()
        self.flip_selected_btn = SmartButton()
        self.mirror_selected_btn = SmartButton()
        self.reset_selected_btn = SmartButton()
        buttons_layout.addWidget(self.select_all_btn)
        buttons_layout.addWidget(self.flip_selected_btn)
        buttons_layout.addLayout(self.mirror_direction_radio_button_layout)
        buttons_layout.addWidget(self.mirror_selected_btn)
        buttons_layout.addWidget(self.reset_selected_btn)

        self.layout().addWidget(self.header)
        # self.layout().addWidget(self.asset_edit_widget)
        self.layout().addLayout(buttons_layout)
        self.layout().addWidget(self.footer_widget)

    def set_controller(self, controller):
        self.header.set_controller(controller)
        self.hierarchy_check_box.stateChanged.connect(
                controller.set_edges_display)
        self.select_all_btn.subscribe(controller.select_all)
        self.flip_selected_btn.subscribe(controller.flip_selected)
        self.mirror_selected_btn.subscribe(controller.mirror_selected)
        self.reset_selected_btn.subscribe(controller.reset_selected)
