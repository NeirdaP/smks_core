from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QGridLayout, QVBoxLayout

from smks_core.src.qt.widgets.buttons.expanding_button import ExpandingButton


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
        self._copy_skin_btn.clicked.connect(self.copy_skin_clicked)
        self._mirror_skin_btn = ExpandingButton(icon='mirror')
        self._mirror_skin_btn.clicked.connect(self.mirror_skin_clicked)

        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)

        grid_layout.addWidget(self._copy_skin_btn, 0, 0)
        grid_layout.addWidget(self._mirror_skin_btn, 0, 1)

        main_layout.addLayout(grid_layout)
        main_layout.addStretch(1)

        self.setLayout(main_layout)
