"""Skin Export Widget."""
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QHBoxLayout

from smks_core.src.python.properties import ctrl_property
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.blocks.file_path_widget import FilePathWidget


class SkinExportWidget(QWidget):
    """Skin Weights import/export tools."""

    ui_name = 'SkinExportWidget'
    icon_name = 'save_weights'

    def __init__(self, parent=None):
        """
        Please make sure to use the set_controller method after instantiating
        this class.
        Args:
            parent:
        """
        super().__init__(parent=parent)
        self._controller = None

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        ie_group_box = QGroupBox('Single Item')

        # Import / Export -----------------------------------------------------
        import_export_layout = QVBoxLayout()
        ie_group_box.setLayout(import_export_layout)

        self.deformable_item_holder = ItemInputWidget(icon='select',
                                                       item_type='deformable',
                                                       multi=False)

        # File path
        self.file_path_widget = FilePathWidget()

        self.import_skin_button = SmartButton(icon=SmartIcon('import'))
        self.export_skin_button = SmartButton(icon=SmartIcon('export'))

        # Add buttons
        ie_btns_layout = QHBoxLayout()
        ie_btns_layout.addWidget(self.import_skin_button)
        ie_btns_layout.addWidget(self.export_skin_button)

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_widget)
        import_export_layout.addLayout(ie_btns_layout)
        # ---------------------------------------------------------------------

        self.layout().addWidget(ie_group_box)
        self.layout().addStretch()

    scene_type = ctrl_property('scene_type', None)
    deformable_item = ctrl_property('deformable_item', None)
    file_export_path = ctrl_property('file_export_path', None)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
        #       __   __
        # |    /  \ /  `  /\  |
        # |___ \__/ \__, /~~\ |___
    @property
    def controller(self):
        return self._controller

    @property
    def model(self):
        return self.controller.model

    @property
    def file_path(self):
        return self.model.file_path

    @property
    def increment(self):
        return True
        # return self.increment_check_box.isChecked()

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    def get_deformable_item(self):
        return self.deformable_item_holder.get()

    def set_controller(self, controller):
        self._controller = controller

        # propagate controller setting to children widgets
        self.deformable_item_holder.set_controller(controller)
        self.file_path_widget.set_controller(controller)

        # initialize default values
        self.deformable_item_holder.set(controller.skin_cluster_geometry)

        # connect widgets to controller callbacks
        self.import_skin_button.subscribe(controller.import_skin)
        self.export_skin_button.subscribe(controller.export_skin)
        self.deformable_item_holder.subscribe(
                controller.set_skin_cluster_geometry)

    def get_file_path_widget(self):
        return self.file_path_widget
