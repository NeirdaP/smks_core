from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QWidget, QLineEdit, QComboBox, QPushButton,
                            QVBoxLayout, QHBoxLayout)

from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SkinClusterInputWidget(QWidget):
    set_skin_cluster_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        select_icon = SmartIcon('select')

        self.setLayout(QVBoxLayout())

        geometry_layout = QHBoxLayout()
        self.geometry_line_edit = QLineEdit('', parent=self)
        self.geometry_line_edit.setToolTip('Geometry')

        self.components_line_edit = QLineEdit('', parent=self)
        self.components_line_edit.setToolTip('Components (Optional)')

        self.load_button = QPushButton(icon=select_icon, parent=self)
        self.load_button.setToolTip('Load geometry from selection')
        self.load_button.clicked.connect(self.set_skin_cluster_clicked)

        geometry_layout.addWidget(self.geometry_line_edit)
        geometry_layout.addWidget(self.load_button)

        self.skin_cluster_line_edit = QLineEdit('', parent=self)
        self.skin_clusters_combo_box = QComboBox(parent=self)

        self.layout().addLayout(geometry_layout)
        self.layout().addWidget(self.skin_clusters_combo_box)
        self.layout().addWidget(self.skin_cluster_line_edit)
        self.layout().addWidget(self.components_line_edit)

    def update_selected_geometry(self, geometry: str):
        self.geometry_line_edit.setText(geometry)

    def update_selected_components(self, components_string: str):
        self.components_line_edit.setText(components_string)

    def update_skin_clusters(self, skin_clusters: list):
        self.skin_clusters_combo_box.clear()
        self.skin_clusters_combo_box.addItems(skin_clusters)

    def update_selected_skin_cluster(self, skin_cluster: str):
        self.skin_cluster_line_edit.setText(skin_cluster)

    def set_combo_box_state(self, state: bool):
        self.skin_clusters_combo_box.setEnabled(state)

    def subscribe(self, func):
        self.load_button.clicked.connect(func)
