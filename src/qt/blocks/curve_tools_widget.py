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

        curve_button = SmartButton(icon=SmartIcon('nurbsCurve'),
                                        text='Create Curve')
        curve_button.clicked.connect(self.create_curve_from_rings_clicked.emit)

        joint_button = SmartButton(icon=SmartIcon('joint'),
                                        text='Create Joints')
        joint_button.clicked.connect(
                self.create_joints_from_rings_clicked.emit)

        both_button = SmartButton(icon=SmartIcon('ik_spline'),
                                  text='Create Curve and Joints')
        both_button.clicked.connect(
                self.create_curve_and_joints_from_rings_clicked.emit)

        rig_curve_button = SmartButton(icon=SmartIcon('nurbsCurve'),
                                            text='Rig Curve')
        rig_curve_button.setToolTip('Rig selected curve')
        rig_curve_button.clicked.connect(self.rig_curve_clicked.emit)

        h_layout = QHBoxLayout()
        h_layout.addWidget(curve_button)
        h_layout.addWidget(joint_button)

        layout.addWidget(GenerateFromCurveWidget())
        layout.addLayout(h_layout)
        layout.addWidget(both_button)
        layout.addWidget(rig_curve_button)
        layout.addStretch()

        self.setLayout(layout)
