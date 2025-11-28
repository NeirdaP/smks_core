from qtpy.QtCore import Qt, Signal
from qtpy.QtWidgets import QWidget, QLabel, QGridLayout, QVBoxLayout

from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.blocks.skin_cluster_input_widget import (
    SkinClusterInputWidget)


class CopySkinWeightsButtonsWidget(QWidget):
    """
    Copy skin weights between selected geometries and/or components
    """
    icon_name = 'copy'

    copy_skin_vertices_clicked = Signal()
    set_source_skin_cluster_clicked = Signal()
    set_dest_skin_cluster_clicked = Signal()
    generate_unique_skin_cluster_clicked = Signal()
    create_new_skin_cluster_clicked = Signal()

    def __init__(self, parent=None):
        """Constructor."""
        super().__init__(parent=parent)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        source_dest_layout = QGridLayout()

        self.copy_skin_vertices_btn = SmartButton(icon='copy_vertices')
        self.copy_skin_vertices_btn.clicked.connect(
                self.copy_skin_vertices_clicked.emit)
        self.copy_skin_vertices_btn.setToolTip('Copy skin weights to '
                                               'selected vertices.')

        # Source Item layout --------------------------------------------------
        self._source_skin_cluster_widget = SkinClusterInputWidget()
        self._source_skin_cluster_widget.setObjectName(
                'source_skin_cluster_widget')
        self._source_skin_cluster_widget.set_skin_cluster_clicked.connect(
                self.set_source_skin_cluster_clicked.emit)

        self._dest_skin_cluster_widget = SkinClusterInputWidget()
        self._dest_skin_cluster_widget.setObjectName(
                'dest_skin_cluster_widget')
        self._dest_skin_cluster_widget.set_skin_cluster_clicked.connect(
                self.set_dest_skin_cluster_clicked.emit)

        self.generate_unique_skin_cluster_btn = SmartButton()
        self.generate_unique_skin_cluster_btn.clicked.connect(
                self.generate_unique_skin_cluster_clicked.emit)

        self.create_new_skin_cluster_btn = SmartButton(icon='create')
        self.create_new_skin_cluster_btn.clicked.connect(
                self.create_new_skin_cluster_clicked.emit)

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
