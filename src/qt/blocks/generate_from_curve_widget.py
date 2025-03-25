from qtpy.QtCore import Qt, Signal
from qtpy.QtGui import QIntValidator, QDoubleValidator
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QLabel, QLineEdit

from smks_core.src.logging import LOGGER

from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class GenerateFromCurveWidget(QWidget):
    """Generate From Curve Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'rig_ik_chain_ui'

    create_chain_from_curve_clicked = Signal()
    create_curve_from_chain_clicked = Signal()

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
        self.joints_amount_line = QLineEdit('', parent=self)
        self.joints_amount_line.setValidator(QIntValidator(parent=self))

        joints_radius_label = QLabel('Joints Radius')
        self.joints_radius_line = QLineEdit('', parent=self)
        self.joints_radius_line.setValidator(QDoubleValidator(parent=self))

        self.up_object_holder = ItemInputWidget(label='(Optional)',
                                                 item_type='Up Object')

        # Button
        create_chain_button = SmartButton(icon=SmartIcon('chain_from_curve'))
        create_chain_button.clicked.connect(
                self.create_chain_from_curve_clicked.emit)

        create_curve_from_chain_button = SmartButton(
                icon=SmartIcon('curve_from_chain'))
        create_curve_from_chain_button.clicked.connect(
                self.create_curve_from_chain_clicked.emit)

        grid_layout.addWidget(joints_amount_label, 0, 0)
        grid_layout.addWidget(self.joints_amount_line, 1, 0)

        grid_layout.addWidget(joints_radius_label, 0, 1)
        grid_layout.addWidget(self.joints_radius_line, 1, 1)

        layout.addLayout(grid_layout)
        layout.addWidget(self.up_object_holder)
        layout.addWidget(create_chain_button)
        layout.addWidget(create_curve_from_chain_button)

        self.setLayout(layout)

    def set_controller(self, ctrl):
        self._controller = ctrl

        self.joints_amount_line.textChanged.connect(ctrl.set_joints_amount)

        self.joints_amount_line.setText(str(self.joints_amount))
        self.joints_radius_line.setText(str(self.joints_radius))

        self.up_object_holder.set(self.up_object)
