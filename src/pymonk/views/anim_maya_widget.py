from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.pymonk.views.blocks.body.anim_body_widget import (
    AnimBodyWidget)
from smks_core.src.pymonk.views.blocks.headers.pycoeur_header import (
    PycoeurHeader)

from smks_core.src.pymonk.views.widgets.pymonk_base_main_maya_widget import (
    PymonkBaseMayaWidget)
from smks_core.src.pymonk.views.blocks.footers.anim_tools_footer_widget import(
    AnimToolsFooterWidget)


class AnimMayaWidget(PymonkBaseMayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'anim_tools_view'
    icon_name = 'anim'

    select_all_anims_clicked = Signal()
    flip_selected_anims_clicked = Signal()
    mirror_selected_anims_clicked = Signal()
    reset_selected_anims_clicked = Signal()

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()

        self._header_widget = PycoeurHeader()
        self._body_widget = AnimBodyWidget()
        self._footer_widget = AnimToolsFooterWidget()

        main_layout.addWidget(self._header_widget)
        main_layout.addWidget(self._body_widget)
        main_layout.addWidget(self._footer_widget)

        self.setLayout(main_layout)

    def set_controller(self, controller):
        self._header_widget.set_controller(controller)
        self.hierarchy_check_box.stateChanged.connect(
                controller.set_edges_display)
        self.select_all_btn.subscribe(controller.select_all)
        self.flip_selected_btn.subscribe(controller.flip_selected)
        self.mirror_selected_btn.subscribe(controller.mirror_selected)
        self.reset_selected_btn.subscribe(controller.reset_selected)
