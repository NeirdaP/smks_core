from qtpy.QtWidgets import QLabel, QVBoxLayout, QHBoxLayout, QCheckBox

from smks_core.src.pymonk.views.widgets.lod_slider import (
    LodSlider)
from smks_core.src.pymonk.views.blocks.footers.abstract_footer_widget import AbstractFooterWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class PycoeurFooterWidget(AbstractFooterWidget):
    def __init__(self):
        super().__init__()

        self.setLayout(QVBoxLayout())

        graph_buttons_layout = QHBoxLayout()

        label = QLabel()
        visibility_icon = SmartIcon('display')

        pixmap = visibility_icon.pixmap(24, 24)
        label.setPixmap(pixmap)
        self.hierarchy_check_box = QCheckBox('Hierarchy')
        self.hierarchy_check_box.setChecked(True)

        self.lod_slider = LodSlider()
        self.lod_slider.setValue(3)

        graph_buttons_layout.addWidget(label)
        graph_buttons_layout.addWidget(self.lod_slider)
        graph_buttons_layout.addStretch(1)
        graph_buttons_layout.addWidget(self.hierarchy_check_box)
        graph_buttons_layout.addStretch(1)
        for widget in (self._fit_view_btn, self._refresh_btn):
            graph_buttons_layout.addWidget(widget)

        buttons_layout = QHBoxLayout()

        self.select_all_btn = SmartButton()
        self.flip_selected_btn = SmartButton()
        self.mirror_selected_btn = SmartButton()
        self.reset_selected_btn = SmartButton()

        buttons_layout.addWidget(self.select_all_btn)
        buttons_layout.addWidget(self.flip_selected_btn)
        buttons_layout.addLayout(self._mirror_direction_radio_button_layout)
        buttons_layout.addWidget(self.mirror_selected_btn)
        buttons_layout.addWidget(self.reset_selected_btn)

        self.layout().addLayout(graph_buttons_layout)
        self.layout().addLayout(buttons_layout)
        
    def set_controller(self, controller):
        super().set_controller(controller)

        self.hierarchy_check_box.stateChanged.connect(
                controller.set_edges_display)

        self.select_all_btn.subscribe(controller.select_all)
        self.flip_selected_btn.subscribe(controller.flip_selected)
        self.mirror_selected_btn.subscribe(controller.mirror_selected)
        self.reset_selected_btn.subscribe(controller.reset_selected)
