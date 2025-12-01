from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QVBoxLayout, QPushButton, QHeaderView,
                            QTableWidget, QTableWidgetItem)

from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.nodes.naming.homonyms import get_scene_homonyms

from smks_core.src.qt.dialogs.maya_widget import MayaWidget


class NameWidget(MayaWidget):
    """My NameDialog docstring ^^"""
    ui_name = 'Name_Dialog'

    def __init__(self):
        super().__init__()

        logger = LOGGER.getLogger('NameUI')
        logger.setLevel(LOGGER.INFO)

        self.homonyms = None
        self.previous_item = None
        self.current_item = None
        self.table = []

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setLayout(layout)

        button = QPushButton('Get Homonyms')
        button.clicked.connect(self.get_homonyms_callback)

        layout.addWidget(button)

        self.create_table_widget()
        layout.addWidget(self.table_widget)

        select_button = QPushButton('Select')
        select_button.clicked.connect(self.select_homonyms)
        layout.addWidget(select_button)

        print_button = QPushButton('Print Homonyms')
        print_button.clicked.connect(self.print_homonyms)
        layout.addWidget(print_button)

        self.get_homonyms_callback()

    def create_table_widget(self):
        self.table_widget = QTableWidget()
        self.table_widget.setSortingEnabled(True)
        self.table_widget.currentItemChanged.connect(
            self.current_item_changed)
        return self.table_widget

    def update_table_widget(self):
        if self.homonyms:
            self.table_widget.setRowCount(len(self.homonyms))
            self.table_widget.setColumnCount(2)
            self.header = QHeaderView(Qt.Horizontal)
            self.header.setResizeMode(QHeaderView.Stretch)
            self.table_widget.setHorizontalHeader(self.header)
            line = 0
            for item_name, amount in self.homonyms.items():
                name_table_widget_item = QTableWidgetItem(item_name)
                self.table_widget.setItem(line, 0, name_table_widget_item)
                self.table.append((name_table_widget_item, item_name))
                amount_table_widget_item = QTableWidgetItem(str(amount))
                self.table_widget.setItem(line, 1, amount_table_widget_item)
                self.table.append((amount_table_widget_item, item_name))
                line += 1
        else:
            self.table_widget.setRowCount(1)
            self.table_widget.setColumnCount(1)
            table_widget_item = QTableWidgetItem(
                    'Scene clear from Homonyms! :)')
            self.table_widget.setItem(0, 0, table_widget_item)

    def get_homonyms_callback(self):
        logger = LOGGER.getLogger('get_homonyms_callback')
        logger.setLevel(LOGGER.INFO)
        self.homonyms = get_scene_homonyms()
        self.update_table_widget()

    def current_item_changed(self, current_item, previous_item):
        for table_item, item_name in self.table:
            if current_item is table_item:
                self.current_item = item_name
        print(('self.current_item: {}'.format(self.current_item)))

    def select_homonyms(self):
        items = cmds.ls(self.current_item, sn=True)
        cmds.select(items, r=True)

    def print_homonyms(self):
        logger = LOGGER.getLogger('print_homonyms')
        logger.setLevel(LOGGER.INFO)

        logger.debug('Homonyms:')
        for table_item, item_name in self.table:
            long_names = cmds.ls(item_name, sn=True)
