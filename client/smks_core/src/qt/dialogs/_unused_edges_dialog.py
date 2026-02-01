from qtpy import QtWidgets

from smks_core.src.pymel.core.get_closest_edges import (get_closest_edges,
                                                        create_closest_rivet)
from smks_core.src.pymel.core.nodes.selection import get_selected_items

from smks_core.src.qt.widgets.maya_widget import MayaWidget


class EdgesModel(object):
    def __init__(self):
        super().__init__()

        self.ref_items = []
        self.geometry = ''

    def set_ref_items(self, input_list):
        self.ref_items = input_list

    def set_geometry(self, input_item):
        self.geometry = input_item


class EdgesWidget(MayaWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.data = EdgesModel()

        vbox = QtWidgets.QVBoxLayout()
        vbox.addWidget(self.user_input_interface())
        vbox.addWidget(self.tools_interface())
        self.setLayout(vbox)

        self.setWindowTitle("Edges Tools")

    def add_selected_ref_items(self):
        self.data.set_ref_items(get_selected_items())
        self.ref_items_line.setText(str(self.data.ref_items))

    def add_selected_geometry(self):
        self.data.set_geometry(get_selected_items()[0])
        self.geometry_line.setText(str(self.data.geometry))

    def get_closest_edges(self):
        ref_items = self.data.ref_items
        geometry = self.data.geometry
        print("getting closest edges...")
        for ref_item in ref_items:
            get_closest_edges(ref_item, geometry)

    def create_closest_rivets(self):
        ref_items = self.data.ref_items
        geometry = self.data.geometry
        print("Creating closest rivets...")
        for ref_item in ref_items:
            create_closest_rivet(ref_item, geometry)

    def user_input_interface(self):
        groupBox = QtWidgets.QGroupBox("User Inputs")

        ref_item_label = QtWidgets.QLabel('ref_item')
        self.ref_items_line = QtWidgets.QLineEdit()
        ref_item_button = QtWidgets.QPushButton('add selected')
        ref_item_button.clicked.connect(self.add_selected_ref_items)

        geometry_label = QtWidgets.QLabel('geometry')
        self.geometry_line = QtWidgets.QLineEdit()
        geometry_button = QtWidgets.QPushButton('add selected')
        geometry_button.clicked.connect(self.add_selected_geometry)

        grid = QtWidgets.QGridLayout()

        grid.addWidget(ref_item_label, 0, 0)
        grid.addWidget(self.ref_items_line, 0, 1)
        grid.addWidget(ref_item_button, 0, 2)

        grid.addWidget(geometry_label, 1, 0)
        grid.addWidget(self.geometry_line, 1, 1)
        grid.addWidget(geometry_button, 1, 2)

        groupBox.setLayout(grid)

        return groupBox

    def tools_interface(self):
        groupBox = QtWidgets.QGroupBox("Tools")

        vbox = QtWidgets.QVBoxLayout()
        get_closest_edges_button = QtWidgets.QPushButton('get_closest_edges')
        get_closest_edges_button.clicked.connect(self.get_closest_edges)

        closest_rivet_button = QtWidgets.QPushButton('create_closest_rivets')
        closest_rivet_button.clicked.connect(self.create_closest_rivets)

        vbox.addWidget(get_closest_edges_button)
        vbox.addWidget(closest_rivet_button)

        groupBox.setLayout(vbox)

        return groupBox


window = EdgesWidget()
window.show()
