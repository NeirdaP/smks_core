"""Curve Tools Widget"""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.blocks.generate_from_curve_widget import (
    GenerateFromCurveWidget)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class CurveToolsWidget(QWidget):
    """Curve Tools Widget"""
    create_curve_from_rings_clicked = Signal()
    create_joints_from_rings_clicked = Signal()
    create_curve_and_joints_from_rings_clicked = Signal()
    rig_curve_clicked = Signal()

    create_chain_from_curve_clicked = Signal()
    create_curve_from_chain_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        layout = QVBoxLayout()

        self.curve_button = SmartButton(icon=SmartIcon('nurbsCurve'),
                                        text='Create Curve')
        self.curve_button.clicked.connect(
                self.create_curve_from_rings_clicked.emit)

        self.joint_button = SmartButton(icon=SmartIcon('joint'),
                                        text='Create Joints')
        self.joint_button.clicked.connect(
                self.create_joints_from_rings_clicked.emit)

        self.both_button = SmartButton(icon=SmartIcon('ik_spline'),
                                       text='Create Curve and Joints')
        self.both_button.clicked.connect(
                self.create_curve_and_joints_from_rings_clicked.emit)

        self.rig_curve_button = SmartButton(icon=SmartIcon('nurbsCurve'),
                                            text='Rig Curve')
        self.rig_curve_button.setToolTip('Rig selected curve')
        self.rig_curve_button.clicked.connect(self.rig_curve_clicked.emit)

        h_layout = QHBoxLayout()
        h_layout.addWidget(self.curve_button)
        h_layout.addWidget(self.joint_button)

        self.generate_from_curve_widget = GenerateFromCurveWidget()
        layout.addWidget(self.generate_from_curve_widget)

        layout.addLayout(h_layout)
        layout.addWidget(self.both_button)
        layout.addWidget(self.rig_curve_button)
        layout.addStretch()

        self.setLayout(layout)

    def set_controller(self, ctrl):
        raise DeprecationWarning('Please stop using set_controller methods '
                                 'and use signals instead.')
        self._controller = ctrl

        settings = {self.curve_button: self.create_curve,
                    self.joint_button: self.create_joints,
                    self.both_button: self.create_both,
                    self.rig_curve_button: self._rig_curve}
        for button, callback in settings.items():
            button.subscribe(callback)

        self.generate_from_curve_widget.set_controller(ctrl)
