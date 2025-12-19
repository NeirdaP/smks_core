from qtpy.QtCore import Qt, Signal
from qtpy.QtGui import QIntValidator, QDoubleValidator
from qtpy.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLabel,
                            QLineEdit, QHBoxLayout)

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform

from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class GenerateFromCurveWidget(QWidget):
    """Generate From Curve Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'rig_ik_chain_ui'

    create_chain_from_curve_clicked = Signal()
    create_curve_from_chain_clicked = Signal()
    joints_amount_changed = Signal(int)

    def __init__(self, parent=None):
        """Constructor."""


        super().__init__(parent=parent)

        # Setup window's properties
        LOGGER.debug('Setting Window Flags...')
        self.setWindowFlags(Qt.Window)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        # self.resize(400, 10)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        grid_layout = QGridLayout()

        joints_amount_label = QLabel('Joints Amount')
        self._joints_amount_line = QLineEdit('', parent=self)
        self._joints_amount_line.setValidator(QIntValidator(parent=self))
        self._joints_amount_line.textChanged.connect(
                self._handle_joints_amount_changed)

        joints_radius_label = QLabel('Joints Radius')
        self._joints_radius_line = QLineEdit('', parent=self)
        self._joints_radius_line.setValidator(QDoubleValidator(parent=self))

        self._up_object_holder = ItemInputWidget(
                label='Up Object(Optional)',
                transform_type=[MayaXform.TRANSFORM, MayaXform.JOINT])

        h_layout = QHBoxLayout()

        # Button
        create_chain_button = SmartButton(icon=SmartIcon(
                'chain_from_curve'), text='Chain From Curve')
        create_chain_button.setToolTip('Create joint chain from curve')
        create_chain_button.clicked.connect(
                self.create_chain_from_curve_clicked.emit)

        create_curve_from_chain_button = SmartButton(
                icon=SmartIcon('curve_from_chain'), text='Curve From Chain')
        create_curve_from_chain_button.setToolTip('Create Curve From Chain')
        create_curve_from_chain_button.clicked.connect(
                self.create_curve_from_chain_clicked.emit)

        h_layout.addWidget(create_chain_button)
        h_layout.addWidget(create_curve_from_chain_button)

        grid_layout.addWidget(joints_amount_label, 0, 0)
        grid_layout.addWidget(self._joints_amount_line, 1, 0)

        grid_layout.addWidget(joints_radius_label, 0, 1)
        grid_layout.addWidget(self._joints_radius_line, 1, 1)

        layout.addLayout(grid_layout)
        layout.addWidget(self._up_object_holder)

        layout.addLayout(h_layout)

        self.setLayout(layout)

    def set_joints_amount(self, joints_amount: int):
        self._joints_amount_line.setText(str(joints_amount))

    def set_joints_radius(self, joints_radius: int):
        self._joints_radius_line.setText(str(joints_radius))

    def set_up_object(self, up_object):
        self._up_object_holder.set(up_object)

    def _handle_joints_amount_changed(self, text: str):
        int_value = int(text)
        LOGGER.info(f'Emitting joints amount changed: {int_value} from text: '
                    f'{text}')
        self.joints_amount_changed.emit(int(text))
