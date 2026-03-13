"""Curve Tools Widget"""
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout

from smks_core.src.qt.blocks.generate_from_curve_widget import (
    GenerateFromCurveWidget)
from smks_core.src.qt.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class CurveToolsWidget(QWidget):
    """Curve Tools Widget"""
    create_curve_from_rings_clicked = Signal()
    create_joints_from_rings_clicked = Signal()
    create_curve_and_joints_from_rings_clicked = Signal()
    rig_curve_clicked = Signal()

    create_chain_from_curve_clicked = Signal()
    create_curve_from_chain_clicked = Signal()
    joints_amount_changed = Signal(int)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        layout = QVBoxLayout()

        curve_button = SmartButton(icon='nurbsCurve',
                                   text='Create Curve',
                                   signal=self.create_curve_from_rings_clicked)

        joint_button = SmartButton(
                icon='joint', text='Create Joints',
                signal=self.create_joints_from_rings_clicked)

        both_button = SmartButton(
                icon='ik_spline', text='Create Curve and Joints',
                signal=self.create_curve_and_joints_from_rings_clicked)

        rig_curve_button = SmartButton(icon='nurbsCurve', text='Rig Curve',
                                       tooltip='Rig selected curve',
                                       signal=self.rig_curve_clicked)

        generate_from_curve_widget = GenerateFromCurveWidget()
        connect_child_signals_to_parent_signals(generate_from_curve_widget,
                                                self)

        h_layout = QHBoxLayout()
        h_layout.addWidget(curve_button)
        h_layout.addWidget(joint_button)

        layout.addWidget(generate_from_curve_widget)
        layout.addLayout(h_layout)
        layout.addWidget(both_button)
        layout.addWidget(rig_curve_button)
        layout.addStretch()

        self.setLayout(layout)


