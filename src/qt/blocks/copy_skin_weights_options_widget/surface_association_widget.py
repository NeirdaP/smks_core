from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QRadioButton, QLabel

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SurfaceAssociation)


class SurfaceAssociationWidget(QWidget):
    surface_association_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        surface_association_layout = QVBoxLayout()
        self._closest_point_rb = QRadioButton(SurfaceAssociation.CLOSEST_POINT,
                                              parent=self)
        self._closest_point_rb.clicked.connect(
                self._handle_closest_point_rb_clicked)

        self._ray_cast_rb = QRadioButton(SurfaceAssociation.RAY_CAST,
                                         parent=self)
        self._ray_cast_rb.clicked.connect(self._handle_ray_cast_rb_clicked)

        self._closest_component_rb = QRadioButton(
                SurfaceAssociation.CLOSEST_COMPONENT, parent=self)
        self._closest_component_rb.clicked.connect(
                self._handle_closest_component_rb_clicked)

        surface_association_layout.addWidget(QLabel('Surface Association:'))
        surface_association_layout.addWidget(self._closest_point_rb)
        surface_association_layout.addWidget(self._ray_cast_rb)
        surface_association_layout.addWidget(self._closest_component_rb)
        surface_association_layout.addStretch()

    def _set_surface_association(self):
        # Get the selected radio button's text
        selected_option = self.sender().text()

        # Emit the custom textSignal with the selected option's text
        LOGGER.info(f'Emitting selected_option: {selected_option}')
        self.surface_association_text_signal.emit(selected_option)

    def set_surface_association(self, value):
        self._ray_cast_rb.setChecked(value == SurfaceAssociation.RAY_CAST)
        self._closest_point_rb.setChecked(
                value == SurfaceAssociation.CLOSEST_POINT)
        self._closest_component_rb.setChecked(
                value == SurfaceAssociation.CLOSEST_COMPONENT)

    def _handle_closest_point_rb_clicked(self):
        self.surface_association_changed.emit(SurfaceAssociation.CLOSEST_POINT)

    def _handle_ray_cast_rb_clicked(self):
        self.surface_association_changed.emit(SurfaceAssociation.RAY_CAST)

    def _handle_closest_component_rb_clicked(self):
        self.surface_association_changed.emit(
                SurfaceAssociation.CLOSEST_COMPONENT)
