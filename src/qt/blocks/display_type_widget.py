from typing import List

from qtpy.QtWidgets import QGroupBox, QVBoxLayout, QHBoxLayout, QCheckBox
from qtpy.QtCore import Signal

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.combo_boxes.display_type_combo_box import (
    DisplayTypeComboBox)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class DisplayTypeWidget(QGroupBox):
    selected_display_type_index_changed = Signal(int)
    set_display_type_clicked = Signal()
    ignore_disabled_state_changed = Signal(bool)
    ignore_connected_state_changed = Signal(bool)
    force_locked_state_changed = Signal(bool)

    def __init__(self, title='Display Type', parent=None):
        """Constructor."""
        super().__init__(title, parent=parent)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        self._display_type_combo_box = DisplayTypeComboBox()
        self._display_type_combo_box.currentIndexChanged.connect(
                self.selected_display_type_index_changed.emit)

        options_layout = QHBoxLayout()
        self._ignore_disabled_check_box = QCheckBox('Ignore Disabled')
        self._ignore_disabled_check_box.stateChanged.connect(
                self.ignore_disabled_state_changed.emit)
        self._ignore_connected_check_box = QCheckBox('Ignore Connected')
        self._ignore_connected_check_box.stateChanged.connect(
                self.ignore_connected_state_changed.emit)
        self._force_locked_check_box = QCheckBox('Force Locked')
        self._force_locked_check_box.stateChanged.connect(
                self.force_locked_state_changed.emit)

        options_layout.addWidget(self._ignore_disabled_check_box)
        options_layout.addWidget(self._ignore_connected_check_box)
        options_layout.addWidget(self._force_locked_check_box)

        set_display_type_btn = SmartButton(icon=SmartIcon('display',
                                                          color='yellow'))
        set_display_type_btn.clicked.connect(
                self.set_display_type_clicked.emit)

        main_layout.addWidget(self._display_type_combo_box)
        main_layout.addLayout(options_layout)
        main_layout.addWidget(set_display_type_btn)

        self.setLayout(main_layout)

    def set_display_types(self, display_types: List):
        self._display_type_combo_box.types = display_types
        self._display_type_combo_box.set_items()

    def set_selected_display_type_index(self, index: int):
        self._display_type_combo_box.setCurrentIndex(index)

    def set_ignore_disabled_state(self, state: bool):
        self._ignore_disabled_check_box.setChecked(state)

    def set_ignore_connected_state(self, state: bool):
        self._ignore_connected_check_box.setChecked(state)

    def set_force_locked_state(self, state: bool):
        self._force_locked_check_box.setChecked(state)
