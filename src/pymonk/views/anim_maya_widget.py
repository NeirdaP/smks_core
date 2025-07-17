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
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)


class AnimMayaWidget(PymonkBaseMayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'anim_tools_view'
    icon_name = 'anim'

    # PycoeurHeader - Signals
    selected_asset_name_changed = Signal(str)

    # AnimBodyWidget - Signals
    select_all_anims_clicked = Signal()
    flip_selected_anims_clicked = Signal()
    mirror_selected_anims_clicked = Signal()
    reset_selected_anims_clicked = Signal()

    # AnimToolsFooterWidget - Signals
    select_additional_anims_clicked = Signal()
    lod_value_changed = Signal(int)

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()

        self._header_widget = PycoeurHeader()
        self._body_widget = AnimBodyWidget()
        self._footer_widget = AnimToolsFooterWidget()

        connect_children_signals_to_parent([self._header_widget,
                                            self._body_widget,
                                            self._footer_widget], self)

        main_layout.addWidget(self._header_widget)
        main_layout.addWidget(self._body_widget)
        main_layout.addWidget(self._footer_widget)

        self.setLayout(main_layout)

    def set_controller(self, controller):
        raise DeprecationWarning('Please use signals instead.')
        self.hierarchy_check_box.stateChanged.connect(
                controller.set_edges_display)
        self.select_all_btn.subscribe(controller.select_all)
        self.flip_selected_btn.subscribe(controller.flip_selected)
        self.mirror_selected_btn.subscribe(controller.mirror_selected)
        self.reset_selected_btn.subscribe(controller.reset_selected)
