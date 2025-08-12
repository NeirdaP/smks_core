# Standard Libraries
from typing import Union, List, Tuple

# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QHBoxLayout, QGridLayout

# Core
from smks_core.src.python.observer_pattern import (
    connect_children_signals_to_parent)
from smks_core.src.qt.blocks.copy_skin_weights_options_widget.\
    influence_association_widget import InfluenceAssociationWidget
from smks_core.src.qt.blocks.copy_skin_weights_options_widget.\
    surface_association_widget import SurfaceAssociationWidget


class CopySkinWeightsOptionsWidget(QWidget):
    surface_association_changed = Signal(str)

    influence_association1_index_changed = Signal(int)
    influence_association2_index_changed = Signal(int)
    influence_association3_index_changed = Signal(int)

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
        main_grid_layout.setColumnStretch(1, 1)
        main_grid_layout.setColumnStretch(2, 0)
        main_grid_layout.addWidget(self._surface_association_widget, 0, 0)
        main_grid_layout.addWidget(QWidget(), 0, 1)
        main_grid_layout.addWidget(self._influence_association_widget, 0, 2)

        main_layout.addLayout(main_grid_layout)
        self.setLayout(main_layout)

    def initialize_influence_association_choices(
            self, influence_associations: Union[List, Tuple]):
        self._influence_association_widget.initialize_choices(
                influence_associations)

    def set_surface_association(self, value):
        self._surface_association_widget.set_surface_association(value)

    def set_influence_association1_index(self, index: int):
        self._influence_association_widget.set_influence_association1_index(
                index)

    def set_influence_association2_index(self, index: int):
        self._influence_association_widget.set_influence_association2_index(
                index)

    def set_influence_association3_index(self, index: int):
        self._influence_association_widget.set_influence_association3_index(
                index)
