from qtpy.QtWidgets import QVBoxLayout, QRadioButton

from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum


class MirrorDirectionRadioButtonLayout(QVBoxLayout):
    """TODO - Convert into a Widget"""
    def __init__(self):
        super().__init__()
        self._controller = None

        for label, value in PymonkEnum.MIRROR_FROM_SIDE.items():
            radio_btn = QRadioButton(label)

            self.addWidget(radio_btn)
            if value == SideName.LEFT:
                self.left_to_right_btn = radio_btn

            elif value == SideName.RIGHT:
                self.right_to_left_btn = radio_btn
        self.left_to_right_btn.setChecked(True)

    def _on_radio_button_toggle(self):
        # Identify which radio button triggered the slot
        sender = self.sender()
        if sender.isChecked():
            side = PymonkEnum.MIRROR_FROM_SIDE.get(sender.text())
            self.controller.model.from_side = side

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        self._controller = controller
        self.left_to_right_btn.toggled.connect(self._on_radio_button_toggle)
        self.right_to_left_btn.toggled.connect(self._on_radio_button_toggle)
