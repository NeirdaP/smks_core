from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QVBoxLayout, QHBoxLayout, QWidget, QInputDialog,
                            QLabel, QDoubleSpinBox)

from smks_core.src.qt.blocks.layouts.aim_axis_combo_menu_layout import (
    AimAxisComboMenuLayout)
from smks_core.src.qt.widgets.buttons.round_buttons import GreenButton
from smks_core.src.smks_utils.maths import Vector3


class SkinProxyNameInputDialog(QInputDialog):
    """Skin Proxy Name Input Dialog"""

    def __init__(self, pre_filled_text=''):
        """Constructor."""
        super().__init__()

        self.setLabelText('Please enter rivet name')
        if pre_filled_text:
            self.setTextValue(pre_filled_text)


class CreateSkinProxyWidget(QWidget):
    """Create Skin Proxy geometry from selected items"""
    icon_name = 'skin_proxy'

    create_skin_proxy_clicked = Signal()
    pre_inter_changed = Signal(float)
    post_inter_changed = Signal(float)
    aim_vector_changed = Signal(Vector3)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()

        options_layout = QHBoxLayout()

        self._aim_axis_layout = AimAxisComboMenuLayout()
        self._aim_axis_layout.value_changed.connect(
                self.aim_vector_changed.emit)

        options_layout.addLayout(self._aim_axis_layout)

        self.pre_inter_label = QLabel('Pre Inter')
        self.post_inter_label = QLabel('Post Inter')

        self._pre_inter_spin_box = QDoubleSpinBox()
        self._pre_inter_spin_box.valueChanged.connect(
                self.pre_inter_changed.emit)

        self._post_inter_spin_box = QDoubleSpinBox()
        self._post_inter_spin_box.valueChanged.connect(
                self.post_inter_changed.emit)

        settings = ((self.pre_inter_label, self._pre_inter_spin_box),
                    (self.post_inter_label, self._post_inter_spin_box))
        for column, widgets in enumerate(settings):
            label, q_double_spin_box = widgets
            inter_layout = QVBoxLayout()
            inter_layout.addWidget(label)
            inter_layout.addWidget(q_double_spin_box)
            options_layout.addLayout(inter_layout)

        self.create_skin_proxy_button = GreenButton(icon='skin_proxy')
        self.create_skin_proxy_button.clicked.connect(
                self.create_skin_proxy_clicked)
        self.create_skin_proxy_button.setToolTip('Create a skin proxy '
                                                 'geometry from selected '
                                                 'joints and bind them with '
                                                 'a skinCluster deformer.')
        main_layout.addLayout(options_layout)
        main_layout.addWidget(self.create_skin_proxy_button)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def set_pre_inter(self, pre_inter_value: float):
        self._pre_inter_spin_box.setValue(pre_inter_value)

    def set_post_inter(self, post_inter_value: float):
        self._post_inter_spin_box.setValue(post_inter_value)

    def initialize_aim_vector_index(self, index: int):
        """Disable signals"""
        self._aim_axis_layout.blockSignals(True)
        self._aim_axis_layout.set_index(index)
        self._aim_axis_layout.blockSignals(False)
