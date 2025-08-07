from typing import List, Union, Tuple

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QComboBox, QLabel


class InfluenceAssociationWidget(QWidget):
    influence_association1_index_changed = Signal(int)
    influence_association2_index_changed = Signal(int)
    influence_association3_index_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)

        grid_layout = QGridLayout()
        self._inf_ass1_cb_box = QComboBox(parent=self)
        self._inf_ass1_cb_box.currentIndexChanged.connect(
                self.influence_association1_index_changed.emit)

        self._inf_ass2_cb_box = QComboBox(parent=self)
        self._inf_ass2_cb_box.currentIndexChanged.connect(
                self.influence_association2_index_changed.emit)

        self._inf_ass3_cb_box = QComboBox(parent=self)
        self._inf_ass3_cb_box.currentIndexChanged.connect(
                self.influence_association3_index_changed.emit)


        label = QLabel('Influence Association:')
        for i, widget in enumerate((self._inf_ass1_cb_box,
                                    self._inf_ass2_cb_box,
                                    self._inf_ass3_cb_box)):
            num = i + 1
            grid_layout.addWidget(QLabel(f'{num}:'), num, 0)
            grid_layout.addWidget(widget, num, 1)

        main_layout.addWidget(label)
        main_layout.addLayout(grid_layout)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def initialize_choices(self, influence_associations: Union[List, Tuple]):
        for cb in (self._inf_ass1_cb_box, self._inf_ass2_cb_box,
                   self._inf_ass3_cb_box):
            cb.addItems(influence_associations)

    def set_influence_association1_index(self, index: int):
        self._inf_ass1_cb_box.setCurrentIndex(index)

    def set_influence_association2_index(self, index: int):
        self._inf_ass2_cb_box.setCurrentIndex(index)

    def set_influence_association3_index(self, index: int):
        self._inf_ass3_cb_box.setCurrentIndex(index)
    # endregion
