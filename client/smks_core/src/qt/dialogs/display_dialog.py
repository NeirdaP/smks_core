from qtpy.QtWidgets import QVBoxLayout
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from maya_tools.supa.lib.py_tools.features.rigging_dialog.view.tabs_widget.create_widget \
    import DisplayWidget
from smks_core.src.qt.blocks.resize_controller_layout import (
    ResizeControllerLayout)
from smks_core.src.qt.blocks.set_members_display_widget import (
    SetMembersDisplayWidget)


class DisplayDialogModel(object):
    def __init__(self):
        super().__init__()


class DisplayWidget(MayaWidget):
    ui_name = 'Display_Dialog'

    def __init__(self, model):
        self.model = model
        super().__init__()

        self.setLayout(QVBoxLayout())

        # Resize Controller ---------------------------------------------------
        self.layout().addLayout(ResizeControllerLayout())

        # Shape Color Display -------------------------------------------------
        # layout.addWidget(shape_color_display_ui.ShapeColorDisplayUi())

        # Set Members Display -------------------------------------------------
        self.layout().addWidget(SetMembersDisplayWidget(model=self.model))
        self.layout().addWidget(DisplayWidget())
        self.layout().addStretch(1)
