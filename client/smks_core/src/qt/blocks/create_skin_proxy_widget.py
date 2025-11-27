from qtpy.QtCore import Qt, Signal
from qtpy.QtGui import QDoubleValidator
from qtpy.QtWidgets import (QVBoxLayout, QWidget, QInputDialog, QLabel,
                            QGridLayout, QDoubleSpinBox)

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.combo_boxes.optional_axis_combo_box import (
    OptionalAxisComboBox)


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

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        # Skin Proxy ----------------------------------------------------------
        self.setLayout(QVBoxLayout())

        options_layout = QGridLayout()
        validator = QDoubleValidator()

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
            label.setAlignment(Qt.AlignCenter)
            # line_edit.setValidator(validator)
            for row, widget in enumerate(widgets):
                options_layout.addWidget(widget, row, column)

        # Axis Combo Box ------------------------------------------------------
        # ----------------------------------------------------------------------
        chain_axis_label = QLabel('Chain Axis')
        chain_axis_label.setAlignment(Qt.AlignCenter)
        self.axis_combo_box = OptionalAxisComboBox()
        options_layout.addWidget(chain_axis_label, 0, 2)
        options_layout.addWidget(self.axis_combo_box, 1, 2)

        # Create Skin Proxy Button --------------------------------------------
        #
        # self.create_skin_proxy_button = sw.ExpandingButton(
        #     sw.SmartIcon('skin_proxy'))
        self.create_skin_proxy_button = SmartButton(icon='skin_proxy')
        self.create_skin_proxy_button.clicked.connect(
                self.create_skin_proxy_clicked)
        # ----------------------------------------------------------------------

        self.layout().addLayout(options_layout)
        self.layout().addWidget(self.create_skin_proxy_button)
        self.layout().addStretch()

    def set_pre_inter(self, pre_inter_value: float):
        self._pre_inter_spin_box.setValue(pre_inter_value)

    def set_post_inter(self, post_inter_value: float):
        self._post_inter_spin_box.setValue(post_inter_value)
