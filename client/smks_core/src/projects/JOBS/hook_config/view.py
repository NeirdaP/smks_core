from qtpy.QtWidgets import QVBoxLayout, QListWidget, QGridLayout, QLabel

from smks_core.src.projects.JOBS.hook_config.controller import (
    HookConfigController)
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class HookConfigWidget(MayaWidget):

    def __init__(self):
        super().__init__()

        self._controller = None

        reload_icon = SmartIcon('refresh')

        self.setWindowTitle('Hook Config')
        layout = QVBoxLayout()
        grid_layout = QGridLayout()
        self.setLayout(layout)

        self.limbs_widget = QListWidget()
        self.props_shopping_widget = QListWidget()

        self.reload_btn = SmartButton(label=None, icon=reload_icon)
        self.add_btn = SmartButton(label=None, icon=reload_icon)

        self.increment_btn = SmartButton(label='^')
        self.decrement_btn = SmartButton(label='v')
        self.increment_btn.setMaximumWidth(20)
        self.decrement_btn.setMaximumWidth(20)

        self.save_btn = SmartButton()

        index_action_layout = QVBoxLayout()
        index_action_layout.addStretch()
        index_action_layout.addWidget(self.increment_btn)
        index_action_layout.addWidget(self.decrement_btn)
        index_action_layout.addStretch()

        grid_layout.addWidget(self.reload_btn, 0, 0)
        grid_layout.addWidget(QLabel('Limbs'), 0, 1)
        grid_layout.addWidget(QLabel('Props Shopping'), 0, 2)
        grid_layout.addLayout(index_action_layout, 1, 0)
        grid_layout.addWidget(self.limbs_widget, 1, 1)
        grid_layout.addWidget(self.props_shopping_widget, 1, 2)

        grid_layout.setColumnMinimumWidth(1, 80)
        grid_layout.setColumnMinimumWidth(2, 80)
        grid_layout.setColumnStretch(0, 0)
        grid_layout.setColumnStretch(1, 100)
        grid_layout.setColumnStretch(2, 100)

        layout.addLayout(grid_layout)
        layout.addWidget(self.save_btn)

    @property
    def controller(self):
        return self._controller

    @property
    def data(self):
        return self.controller.data

    def reload_data(self):
        self.controller.load_data_from_file()
        self.update_limbs_widget()

    def update_limbs_widget(self):
        self.limbs_widget.clear()
        limbs = self.controller.limbs
        self.limbs_widget.addItems(limbs)
        self.limbs_widget.addItems(self.data.keys())

    def update_props_shopping(self, limb):
        if limb:
            self.props_shopping_widget.clear()
            self.props_shopping_widget.addItems(self.data[limb])
            self.controller.set_selected_limb(limb)

    def select_limb_index(self, index: int):
        self.limbs_widget.setCurrentRow(index)

    def set_controller(self, controller: HookConfigController):
        self._controller = controller

        self.update_limbs_widget()
        self.limbs_widget.currentTextChanged.connect(
                self.update_props_shopping)

        self.reload_btn.subscribe(self.reload_data)
        self.increment_btn.subscribe(controller.move_key_down)
        self.decrement_btn.subscribe(controller.move_key_up)

        self.save_btn.subscribe(controller.save_data)
