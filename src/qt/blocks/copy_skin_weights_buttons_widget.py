from qtpy.QtCore import Qt
from qtpy.QtWidgets import QWidget, QLabel, QGridLayout, QVBoxLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.qt.blocks.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class CopySkinWeightsButtonsWidget(QWidget):
    """
    Copy skin weights between selected geometries and/or components
    """
    icon_name = 'copy'

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)
        self._controller = None

        copy_vertices = SmartIcon('copy_vertices')

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        source_dest_layout = QGridLayout()

        self.copy_skin_vertices_btn = SmartButton(icon=copy_vertices)
        self.copy_skin_vertices_btn.enable_icon()

        # Source Item layout --------------------------------------------------
        self._source_skin_cluster_widget = SkinClusterInputWidget()
        self._source_skin_cluster_widget.setObjectName(
                'source_skin_cluster_widget')

        self._dest_skin_cluster_widget = SkinClusterInputWidget()
        self._dest_skin_cluster_widget.setObjectName(
                'dest_skin_cluster_widget')

        self.generate_unique_skin_cluster_btn = SmartButton()
        self.create_new_skin_cluster_btn = SmartButton(icon=SmartIcon(
                'create'))

        source_label = QLabel('Source')
        source_label.setAlignment(Qt.AlignCenter)
        destination_label = QLabel('Destination')
        destination_label.setAlignment(Qt.AlignCenter)

        source_dest_layout.addWidget(source_label, 0, 0)
        source_dest_layout.addWidget(destination_label, 0, 1)
        source_dest_layout.addWidget(self._source_skin_cluster_widget, 1, 0)
        source_dest_layout.addWidget(self._dest_skin_cluster_widget, 1, 1)
        source_dest_layout.addWidget(self.generate_unique_skin_cluster_btn,
                                     2, 0)
        source_dest_layout.addWidget(self.create_new_skin_cluster_btn, 2,
                                     1)

        self.layout().addLayout(source_dest_layout)
        self.layout().addWidget(self.copy_skin_vertices_btn)

    def update_source_geometry(self, geometry):
        self._source_skin_cluster_widget.update_selected_geometry(geometry)

    def update_destination_geometry(self, geometry):
        self._dest_skin_cluster_widget.update_selected_geometry(geometry)

    def set_controller(self, controller):
        """
        TODO - Use signals instead of set_controller method
        Set self._controller with given controller and transmit it to any
        attribute that requires it to function.
        Args:
            controller MayaRiggingController: controller instance
        """
        self._controller = controller

        self._source_skin_cluster_widget.subscribe(
                controller.set_source_geometry_from_selection)
        self._dest_skin_cluster_widget.subscribe(
                controller.set_destination_geometry_from_selection)

        self.generate_unique_skin_cluster_btn.subscribe(
                controller.create_unique_skin_cluster_duplicate)

        self.create_new_skin_cluster_btn.subscribe(
                controller.create_new_dest_skin_cluster)

        self.copy_skin_vertices_btn.subscribe(controller.copy_skin_vertices)
