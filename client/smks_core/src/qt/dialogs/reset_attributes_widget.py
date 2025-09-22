"""Reset Attributes Ui."""
from qtpy.QtWidgets import QWidget, QGridLayout, QVBoxLayout, QCheckBox
from qtpy.QtCore import Signal

from smks_core.src.qt.dialogs.maya_widget import MayaWidget
from smks_core.src.qt.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

BASE_XFORMS = 'trs'
AXES = 'xyz'
XFORMS_DICT = {'t': 'translate', 'r': 'rotate', 's': 'scale'}


class ResetAttributesMayaWidget(MayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Dialog'

    translate_attributes_changed = Signal(bool)
    rotate_attributes_changed = Signal(bool)
    scale_attributes_changed = Signal(bool)
    user_defined_attributes_changed = Signal(bool)
    reset_attr_clicked = Signal()

    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        self._widget = ResetAttributesWidget(parent=self)
        connect_child_signals_to_parent_signals(self._widget, self)
        main_layout.addWidget(self._widget)
        self.setLayout(main_layout)



class ResetAttributesRigMayaWidget(MayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Dialog'

    translate_attributes_changed = Signal(bool)
    rotate_attributes_changed = Signal(bool)
    scale_attributes_changed = Signal(bool)
    user_defined_attributes_changed = Signal(bool)
    reset_attr_clicked = Signal()

    store_reset_data_clicked = Signal()
    query_reset_data_clicked = Signal()

    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        self._widget = ResetAttributesRigWidget(parent=self)
        connect_child_signals_to_parent_signals(self._widget, self)
        main_layout.addWidget(self._widget)
        self.setLayout(main_layout)


class ResetAttributesWidget(QWidget):
    """Reset Attributes UI."""
    translate_attributes_changed = Signal(bool)
    rotate_attributes_changed = Signal(bool)
    scale_attributes_changed = Signal(bool)
    user_defined_attributes_changed = Signal(bool)
    reset_attr_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        main_layout = QGridLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)

        # self.check_boxes = []
        check_boxes_layout = QVBoxLayout()

        self._t_checkbox = QCheckBox('Translates')
        self._t_checkbox.stateChanged.connect(
                self.translate_attributes_changed.emit)

        self._r_checkbox = QCheckBox('Rotates')
        self._r_checkbox.stateChanged.connect(
                self.rotate_attributes_changed.emit)

        self._s_checkbox = QCheckBox('Scales')
        self._s_checkbox.stateChanged.connect(
                self.scale_attributes_changed.emit)

        self._user_defined_checkbox = QCheckBox('User defined')
        self._user_defined_checkbox.stateChanged.connect(
                self.user_defined_attributes_changed.emit)

        check_boxes_layout.addWidget(self._t_checkbox)
        check_boxes_layout.addWidget(self._r_checkbox)
        check_boxes_layout.addWidget(self._s_checkbox)
        check_boxes_layout.addWidget(self._user_defined_checkbox)

        # for channel in BASE_XFORMS:
        #     check_box = QtWidgets.QCheckBox(channel)
        #     check_boxes_layout.addWidget(check_box)
        #     self.check_boxes.append(check_box)
        # self.t_checkbox, self.r_check_box, self.s_checkbox = self.check_boxes
        # # check_boxes_layout.addStretch(10)

        self.reset_attr_btn = SmartButton(icon='reset_attributes')
        self.reset_attr_btn.clicked.connect(self.reset_attr_clicked)

        main_layout.addLayout(check_boxes_layout, 0, 0)
        main_layout.addWidget(self.reset_attr_btn, 0, 1)

        self.setLayout(main_layout)

        self._init_ui()

    @property
    def model(self):
        return self._model

    def set_controller(self, controller):
        """TODO - Use Signals instead"""
        self.reset_attr_btn.subscribe(controller.reset_attributes)

    def _init_ui(self):
        # LOGGER.debug(
        #     'self.model.ignored_xforms: {}'.format(self.model.ignored_xforms))
        # for check_box, xform_short in zip(self.check_boxes, BASE_XFORMS):
        #     state = (1 - int(xform_short in self.model.ignored_xforms))
        #     LOGGER.debug('setting check_box {} at state {}'.format(
        #         check_box.text(), state))
        #     check_box.setChecked(state)

        # LOGGER.debug(
        #     'self._get_ignored_xforms(): {}'.format(
        #         self._get_ignored_xforms()))
        # for check_box in self.check_boxes:
        #     check_box.stateChanged.connect(self._update_ignored_xforms)
        # LOGGER.debug(
        #     'self._get_ignored_xforms(): {}'.format(
        #         self._get_ignored_xforms()))
        self._t_checkbox.setChecked(True)
        self._r_checkbox.setChecked(True)
        self._s_checkbox.setChecked(True)
        self._user_defined_checkbox.setChecked(True)

    # QPushButton clicked callbacks

    # def _update_ignored_xforms(self):
    #     self.model.ignored_xforms = ''
    #     for xform_short, check_box in zip(BASE_XFORMS, self.check_boxes):
    #         self.model.ignored_xforms += (
    #             xform_short * (1 - int(check_box.isChecked()))
    #         )
    #     LOGGER.debug('self.model.ignored_xforms are now: {}'.format(
    #         self.model.ignored_xforms))

    # def _get_exceptions(self):
    #     return self.model.exceptions + self.ignored_channels()

    # QCheckBox stateChanged callbacks
    # @decorators.notify_user



class ResetAttributesRigWidget(ResetAttributesWidget):
    """Reset Attributes UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Rig_Dialog'

    store_reset_data_clicked = Signal()
    query_reset_data_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        buttons_layout = QVBoxLayout()

        self.query_reset_data_btn = SmartButton(icon=SmartIcon('query'))
        self.store_reset_data_btn = SmartButton(icon=SmartIcon('store'))
        buttons_layout.addWidget(self.store_reset_data_btn)
        buttons_layout.addWidget(self.store_reset_data_btn)

        self.layout().addLayout(buttons_layout, 0, 1)
