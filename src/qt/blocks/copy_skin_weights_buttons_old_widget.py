from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QGridLayout, QVBoxLayout

from smks_core.src.qt.widgets.buttons.expanding_button import (
    ExpandingButton)


class MassCopySkinWeightsButtonsWidget(QWidget):
    """
    Copy skin weights between selected geometries and/or components
    """
    icon_name = 'copy'

    copy_skin_clicked = Signal()
    mirror_skin_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()

        grid_layout = QGridLayout()

        for column, stretch in enumerate([20, 20, 80]):
            grid_layout.setColumnStretch(column, stretch)

        # Copy Skin vertices Layout -------------------------------------------
        copy_skin_vertices_layout = QVBoxLayout()

        # Buttons ----------------------------------------------------
        self._copy_skin_btn = ExpandingButton(icon='copy')
        self._mirror_skin_btn = ExpandingButton(icon='mirror')

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)

        grid_layout.addWidget(self._copy_skin_btn, 0, 0)
        grid_layout.addWidget(self._mirror_skin_btn, 0, 1)

        main_layout.addLayout(grid_layout)
        main_layout.addStretch(1)

        self.setLayout(main_layout)

    def set_controller(self, controller):
        """
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._copy_skin_btn.subscribe(controller.copy_skin)
        self._mirror_skin_btn.subscribe(controller._mirror_skin)
