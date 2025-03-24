from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.maya.selection.pymel import get_selected_transforms
from smks_core.src.qt.dialogs.maya_dialog import MayaDialog
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class GeometriesDialog(MayaDialog):
    """Animation UI."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Geometries Dialog'

    @property
    def selected_transforms(self):
        return get_selected_transforms()

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self):
        super().__init__()

        self.select_in_mesh_btn = SmartButton()
        self.select_out_mesh_btn = SmartButton()
        self.connect_btn = SmartButton()

        self.setLayout(QVBoxLayout())
        self.layout().addWidget(self.select_in_mesh_btn)
        self.layout().addWidget(self.select_out_mesh_btn)
        self.layout().addWidget(self.connect_btn)

    def set_controller(self, controller):
        self.select_in_mesh_btn.subscribe(controller.select_in_mesh)
        self.select_out_mesh_btn.subscribe(controller.select_out_mesh)
        self.connect_btn.subscribe(controller.connect_out_to_in_mesh)
