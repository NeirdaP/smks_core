from pathlib import Path

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QHBoxLayout

from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.python.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.python.properties import ctrl_property
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.blocks.file_path_widget import FilePathWidget


class _SkinExportWidget(QWidget):
    """Skin Weights import/export tools."""

    ui_name = 'SkinExportWidget'
    icon_name = 'save_weights'

    deformable_item_changed = Signal(ItemChange)
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)

    def __init__(self, parent=None):
        """
        Please make sure to use the set_controller method after instantiating
        this class.
        Args:
            parent:
        """
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        # Import / Export -----------------------------------------------------
        ie_group_box = QGroupBox('Single Item')

        import_export_layout = QVBoxLayout()

        self.deformable_item_holder = ItemInputWidget(
                icon='select',
                shape_type=(MayaShapeType.MESH, MayaShapeType.NURBS_CURVE,
                            MayaShapeType.LATTICE,
                            MayaShapeType.NURBS_SURFACE),
                multi=False)
        self.deformable_item_holder.item_changed.connect(
                self.deformable_item_changed.emit)

        # File path
        self.file_path_widget = FilePathWidget()
        connect_child_signals_to_parent_signals(self.file_path_widget, self)

        self.import_skin_button = SmartButton(icon=SmartIcon('import'))
        self.export_skin_button = SmartButton(icon=SmartIcon('export'))

        # Add buttons
        ie_btns_layout = QHBoxLayout()
        ie_btns_layout.addWidget(self.import_skin_button)
        ie_btns_layout.addWidget(self.export_skin_button)

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_widget)
        import_export_layout.addLayout(ie_btns_layout)

        ie_group_box.setLayout(import_export_layout)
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
    def file_path(self):
        return self.model.file_path

    @property
    def increment(self):
        return True
        # return self.increment_check_box.isChecked()

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/

    # region Public Methods
    def set_item_path(self, path: Path):
        self.file_path_widget.set_path(path)

    def get_deformable_item(self):
        return self.deformable_item_holder.get()

    # Deprecated
    def get_file_path_widget(self):
        return self.file_path_widget

    def set_controller(self, controller):
        raise DeprecationWarning('Please use signals instead')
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
    # endregion
