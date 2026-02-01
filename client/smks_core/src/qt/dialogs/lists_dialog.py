# Qtpy
from qtpy.QtWidgets import QVBoxLayout, QGridLayout, QListWidget

# Core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.lists import get_mismatching_items

# Core - Maya
from smks_core.src.pymel.core.nodes.selection import select_items

# Core - Qt
from smks_core.src.qt.widgets.maya_widget import MayaWidget
from smks_core.src.qt.blocks.item_input_widget import ItemInputWidget
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton


class ListsWidget(MayaWidget):
    ui_name = 'Shaders_Dialog'

    def __init__(self):
        super().__init__()

        self.setLayout(QVBoxLayout())

        grid_layout = QGridLayout()
        self.list1_holder = ItemInputWidget(
            label='list1', transform_type='item', multi=True)
        self.list2_holder = ItemInputWidget(
            label='list2', transform_type='item', multi=True)
        self.items1_wid = QListWidget()
        self.items2_wid = QListWidget()

        grid_layout.addWidget(self.list1_holder, 0, 0)
        grid_layout.addWidget(self.list2_holder, 0, 1)
        grid_layout.addWidget(self.items1_wid, 1, 0)
        grid_layout.addWidget(self.items2_wid, 1, 1)
        grid_layout.addWidget(SmartButton(self._select_items1), 2, 0)
        grid_layout.addWidget(SmartButton(self._select_items2), 2, 1)

        self.layout().addLayout(grid_layout)
        self.layout().addWidget(SmartButton(self._compare_lists))

    @property
    def list1(self):
        return self.list1_holder.get()

    @property
    def list2(self):
        return self.list2_holder.get()

    def _select_items1(self):
        """Select items listed in the list above."""
        select_items(list(self.items1_wid.items()))

    def _select_items2(self):
        """Select items listed in the list above."""
        select_items(list(self.items2_wid.items()))

    def _compare_lists(self):
        """
        Compare the gwo given selection lists to identify mismatching items
        among them.
        """
        mismatching_items = get_mismatching_items(self.list1, self.list2)
        LOGGER.info(f'mismatching_items: {mismatching_items}')
