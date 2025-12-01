from pathlib import Path

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QHBoxLayout

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.qt.observer_pattern import (
    connect_child_signals_to_parent_signals)
from smks_core.src.qt.signals import ItemChange
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.blocks.file_path_widget.file_path_widget import FilePathWidget


class _SkinExportWidget(QWidget):
    """Skin Weights import/export tools."""

    ui_name = 'SkinExportWidget'
    icon_name = 'save_weights'

    deformable_item_changed = Signal(ItemChange)

    # FilePathWidget
    reset_clicked = Signal()
    browse_clicked = Signal()
    file_path_changed = Signal(str)

    # SmartButtons
    import_skin_from_path_clicked = Signal()
    export_skin_to_path_clicked = Signal()

    def __init__(self, parent=None):
        """
        Please make sure to use the set_controller method after instantiating
        this class.
        Args:
            parent:
        """
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Import / Export -----------------------------------------------------
        ie_group_box = QGroupBox('Single Item')

        import_export_layout = QVBoxLayout()

        self.deformable_item_holder = ItemInputWidget(
                icon='select',
                shape_type=[MayaShapeType.MESH,
                            MayaShapeType.NURBS_CURVE,
                            MayaShapeType.LATTICE,
                            MayaShapeType.NURBS_SURFACE],
                multi=False)
        self.deformable_item_holder.item_changed.connect(
                self.deformable_item_changed.emit)

        # File path
        self.file_path_widget = FilePathWidget()
        connect_child_signals_to_parent_signals(self.file_path_widget, self)

        self._import_skin_button = SmartButton(icon=SmartIcon('import'))
        self._import_skin_button.clicked.connect(
                self._handle_import_skin_clicked)
        self._export_skin_button = SmartButton(icon=SmartIcon('export'))
        self._export_skin_button.clicked.connect(
                self.export_skin_to_path_clicked)

        # Add buttons
        ie_btns_layout = QHBoxLayout()
        ie_btns_layout.addWidget(self._import_skin_button)
        ie_btns_layout.addWidget(self._export_skin_button)

        import_export_layout.addWidget(self.deformable_item_holder)
        import_export_layout.addWidget(self.file_path_widget)
        import_export_layout.addLayout(ie_btns_layout)

        ie_group_box.setLayout(import_export_layout)
        # ---------------------------------------------------------------------

        main_layout.addWidget(ie_group_box)
        main_layout.addStretch()

        self.setLayout(main_layout)

    # region Public Methods
    def set_item_path(self, path: Path):
        self.file_path_widget.set_path(path)

    def get_deformable_item(self):
        return self.deformable_item_holder.get()

    def _handle_import_skin_clicked(self):
        LOGGER.info('import_skin_from_path_clicked signal emitting')
        self.import_skin_from_path_clicked.emit()
    # endregion
