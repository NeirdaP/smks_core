from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QGridLayout, QVBoxLayout, QHBoxLayout,
                            QRadioButton, QComboBox, QLabel)

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.deformers.skin_clusters.constants import \
    INFLUENCE_ASSOCIATIONS
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    SurfaceAssociation)


class CopySkinWeightsOptionsWidget(QWidget):
    surface_association_text_signal = Signal(str)

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        h_layout = QHBoxLayout()

        main_grid_layout = QGridLayout()

        # Surface association -------------------------------------------------
        surface_association_layout = QVBoxLayout()
        self.closest_point_rb = QRadioButton(SurfaceAssociation.CLOSEST_POINT)
        self.ray_cast_rb = QRadioButton(SurfaceAssociation.RAY_CAST)
        self.closest_component_rb = QRadioButton(
                SurfaceAssociation.CLOSEST_COMPONENT)

        surface_association_layout.addWidget(QLabel('Surface Association:'))
        surface_association_layout.addWidget(self.closest_point_rb)
        surface_association_layout.addWidget(self.ray_cast_rb)
        surface_association_layout.addWidget(self.closest_component_rb)
        surface_association_layout.addStretch()

        # Influence association -----------------------------------------------
        influence_association_layout = QVBoxLayout()
        grid_layout = QGridLayout()
        self.inf_ass1_cb_box = QComboBox()
        self.inf_ass2_cb_box = QComboBox()
        self.inf_ass3_cb_box = QComboBox()

        label = QLabel('Influence Association:')
        for i, widget in enumerate((self.inf_ass1_cb_box,
                                    self.inf_ass2_cb_box,
                                    self.inf_ass3_cb_box)):
            num = i + 1
            grid_layout.addWidget(QLabel(f'{num}:'), num, 0)
            grid_layout.addWidget(widget, num, 1)

        influence_association_layout.addWidget(label)
        influence_association_layout.addLayout(grid_layout)
        influence_association_layout.addStretch()
        # ---------------------------------------------------------------------

        main_grid_layout.setColumnStretch(0, 0)
        main_grid_layout.setColumnStretch(1, 0)
        main_grid_layout.addLayout(surface_association_layout, 0, 0)
        main_grid_layout.addLayout(influence_association_layout, 0, 1)
        # main_grid_layout.addWidget(QWidget(), 0, 2)

        h_layout.addLayout(main_grid_layout)
        h_layout.addStretch()
        self.layout().addLayout(h_layout)

    @property
    def controller(self):
        return self._controller

    def _set_surface_association(self):
        # Get the selected radio button's text
        selected_option = self.sender().text()

        # Emit the custom textSignal with the selected option's text
        LOGGER.info(f'Emitting selected_option: {selected_option}')
        self.surface_association_text_signal.emit(selected_option)

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._controller = controller

        self.closest_point_rb.clicked.connect(self._set_surface_association)
        self.ray_cast_rb.clicked.connect(self._set_surface_association)
        self.closest_component_rb.clicked.connect(
                self._set_surface_association)

        for cb in (self.inf_ass1_cb_box,
                   self.inf_ass2_cb_box,
                   self.inf_ass3_cb_box):
            cb.addItems(INFLUENCE_ASSOCIATIONS)
        self.inf_ass1_cb_box.currentIndexChanged.connect(
            controller.set_influence_association1)
        self.inf_ass2_cb_box.currentIndexChanged.connect(
            controller.set_influence_association2)
        self.inf_ass3_cb_box.currentIndexChanged.connect(
            controller.set_influence_association3)
        self.surface_association_text_signal.connect(
            controller.set_surface_association)

        self.closest_component_rb.setChecked(True)
        self.inf_ass1_cb_box.setCurrentText(controller.influence_association1)
        self.inf_ass2_cb_box.setCurrentText(controller.influence_association2)
        self.inf_ass3_cb_box.setCurrentText(controller.influence_association3)
