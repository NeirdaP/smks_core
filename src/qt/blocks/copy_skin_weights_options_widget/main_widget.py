from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QHBoxLayout, QGridLayout)

from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.blocks.copy_skin_weights_options_widget.\
    influence_association_widget import InfluenceAssociationWidget
from smks_core.src.qt.blocks.copy_skin_weights_options_widget.\
    surface_association_widget import SurfaceAssociationWidget


class CopySkinWeightsOptionsWidget(QWidget):
    surface_association_changed = Signal(str)

    influence_association1_changed = Signal(str)
    influence_association2_changed = Signal(str)
    influence_association3_changed = Signal(str)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        main_grid_layout = QGridLayout()

        self._surface_association_widget = SurfaceAssociationWidget(
                parent=self)
        self._influence_association_widget = InfluenceAssociationWidget(
                parent=self)

        connect_children_signals_to_parent([
            self._surface_association_widget,
            self._influence_association_widget], self)

        main_grid_layout.setColumnStretch(0, 0)
        main_grid_layout.setColumnStretch(1, 0)
        main_grid_layout.addWidget(self._surface_association_widget, 0, 0)
        main_grid_layout.addWidget(self._influence_association_widget, 0, 1)

        main_layout.addLayout(main_grid_layout)
        self.setLayout(main_layout)

    def set_surface_association(self, value):
        self._surface_association_widget.set_surface_association(value)

    def set_influence_association1(self, value):
        self._influence_association_widget.set_influence_association1(value)

    def set_influence_association2(self, value):
        self._influence_association_widget.set_influence_association2(value)

    def set_influence_association3(self, value):
        self._influence_association_widget.set_influence_association3(value)
