from qtpy import QtCore
from qtpy.QtGui import QDoubleValidator
from qtpy.QtWidgets import (QVBoxLayout, QWidget, QInputDialog, QLabel,
                            QGridLayout, QDoubleSpinBox)

import smks_core.src.qt.widgets.combo_boxes.optional_axis_combo_box
from smks_core.src.python.properties import model_property
from smks_core.src.python.functions import get_nice_name_from_function
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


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

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        self._controller = None

        # Skin Proxy ----------------------------------------------------------
        self.setLayout(QVBoxLayout())

        options_layout = QGridLayout()
        validator = QDoubleValidator()

        self.pre_inter_label = QLabel()
        self.post_inter_label = QLabel()
        self.pre_inter_spin_box = QDoubleSpinBox()
        self.post_inter_spin_box = QDoubleSpinBox()

        settings = ((self.pre_inter_label, self.pre_inter_spin_box),
                    (self.post_inter_label, self.post_inter_spin_box))
        for column, widgets in enumerate(settings):
            label, q_double_spin_box = widgets
            label.setAlignment(QtCore.Qt.AlignCenter)
            # line_edit.setValidator(validator)
            for row, widget in enumerate(widgets):
                options_layout.addWidget(widget, row, column)

        # Axis Combo Box ------------------------------------------------------
        # ----------------------------------------------------------------------
        chain_axis_label = QLabel('Chain Axis')
        chain_axis_label.setAlignment(QtCore.Qt.AlignCenter)
        self.axis_combo_box = smks_core.src.qt.widgets.combo_boxes.optional_axis_combo_box.OptionalAxisComboBox()
        options_layout.addWidget(chain_axis_label, 0, 2)
        options_layout.addWidget(self.axis_combo_box, 1, 2)

        # Create Skin Proxy Button --------------------------------------------
        #
        # self.create_skin_proxy_button = sw.ExpandingButton(
        #     sw.SmartIcon('skin_proxy'))
        self.create_skin_proxy_button = SmartButton()
        # ----------------------------------------------------------------------

        self.layout().addLayout(options_layout)
        self.layout().addWidget(self.create_skin_proxy_button)
        self.layout().addStretch()

    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    pre_inter = model_property('pre_inter', None)
    post_inter = model_property('post_inter', None)

    def _set_pre_inter(self, value):
        """
        Set models attr to text value
        :param value: new pre_inter text
        :type value: float
        """
        self.model.pre_inter = value

    def _set_post_inter(self, value):
        """
        Set models attr to text value
        :param value: new pre_inter text
        :type value: float
        """
        self.model.post_inter = value

    def set_controller(self, controller):
        """
        TODO - Use signals instead of set_controller method
        Args:
            controller:

        Returns:

        """
        self._controller = controller
        settings = (
            (self.pre_inter_label, self.pre_inter_spin_box, self.pre_inter,
             self._set_pre_inter),
            (self.post_inter_label, self.post_inter_spin_box, self.post_inter,
             self._set_post_inter))
        for label, q_double_spin_box, model_var, callback in settings:
            q_double_spin_box.setValue(model_var)
            label.setText(get_nice_name_from_function(callback))
            q_double_spin_box.valueChanged.connect(callback)
        self.create_skin_proxy_button.subscribe(controller.create_skin_proxy)
