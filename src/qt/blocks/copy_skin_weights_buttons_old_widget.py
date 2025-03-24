from qtpy.QtWidgets import QWidget, QGridLayout, QVBoxLayout

from smks_core.src.qt.widgets.buttons.expanding_button import (
    ExpandingButton)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class MassCopySkinWeightsButtonsWidget(QWidget):
    """
    Copy skin weights between selected geometries and/or components
    """
    icon_name = 'copy'

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()

        for column, stretch in enumerate([20, 20, 80]):
            grid_layout.setColumnStretch(column, stretch)

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QVBoxLayout()

        # Buttons ----------------------------------------------------
        copy_icon = SmartIcon('copy')
        mirror_icon = SmartIcon('mirror')
        self.copy_skin_btn = ExpandingButton(icon=copy_icon, label=0)

        self.mirror_skin_btn = ExpandingButton(icon=mirror_icon, label=0)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)

        grid_layout.addWidget(self.copy_skin_btn, 0, 0)
        grid_layout.addWidget(self.mirror_skin_btn, 0, 1)

        self.layout().addLayout(grid_layout)
        self.layout().addStretch(1)

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._controller = controller

        self.copy_skin_btn.subscribe(controller.copy_skin)
        self.mirror_skin_btn.subscribe(controller._mirror_skin)
