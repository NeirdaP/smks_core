from __future__ import annotations

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.pymel.core.nodes.selection import get_selected_transforms
from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class GeometriesMayaWidget(MayaWidget):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Geometries Dialog'

    select_in_mesh_clicked = Signal()
    select_out_mesh_clicked = Signal()
    connect_meshes_clicked = Signal()

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self):
        super().__init__()

        select_in_mesh_btn = SmartButton()
        select_in_mesh_btn.clicked.connect(self.select_in_mesh_clicked)

        select_out_mesh_btn = SmartButton()
        select_out_mesh_btn.clicked.connect(self.select_out_mesh_clicked)

        connect_btn = SmartButton()
        connect_btn.clicked.connect(self.connect_meshes_clicked)

        self.setLayout(QVBoxLayout())
        self.layout().addWidget(select_in_mesh_btn)
        self.layout().addWidget(select_out_mesh_btn)
        self.layout().addWidget(connect_btn)
