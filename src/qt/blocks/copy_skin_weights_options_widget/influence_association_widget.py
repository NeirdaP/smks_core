from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QComboBox, QLabel

from smks_core.src.maya.nodes.deformers.skin_clusters.constants import (
    INFLUENCE_ASSOCIATIONS)
from smks_core.src.maya.nodes.deformers.skin_clusters.enums import (
    InfluenceAssociation)


class InfluenceAssociationWidget(QWidget):
    influence_association1_changed = Signal(str)
    influence_association2_changed = Signal(str)
    influence_association3_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        influence_association_layout = QVBoxLayout()
        grid_layout = QGridLayout()
        self._inf_ass1_cb_box = QComboBox(parent=self)
        self._inf_ass1_cb_box.currentIndexChanged.connect(
                self._handle_inf_ass1_index_changed)

        self._inf_ass2_cb_box = QComboBox(parent=self)
        self._inf_ass2_cb_box.currentIndexChanged.connect(
                self._handle_inf_ass2_index_changed)

        self._inf_ass3_cb_box = QComboBox(parent=self)
        self._inf_ass3_cb_box.currentIndexChanged.connect(
                self._handle_inf_ass3_index_changed)

        for cb in (
        self._inf_ass1_cb_box, self._inf_ass2_cb_box, self._inf_ass3_cb_box):
            cb.addItems(INFLUENCE_ASSOCIATIONS)

        label = QLabel('Influence Association:')
        for i, widget in enumerate((self._inf_ass1_cb_box,
                                    self._inf_ass2_cb_box,
                                    self._inf_ass3_cb_box)):
            num = i + 1
            grid_layout.addWidget(QLabel(f'{num}:'), num, 0)
            grid_layout.addWidget(widget, num, 1)

        influence_association_layout.addWidget(label)
        influence_association_layout.addLayout(grid_layout)
        influence_association_layout.addStretch()

    def set_influence_association1(
            self, influence_association: InfluenceAssociation):
        self._inf_ass1_cb_box.setCurrentText(influence_association)

    def set_influence_association2(self,
            influence_association: InfluenceAssociation):
        self._inf_ass2_cb_box.setCurrentText(influence_association)

    def set_influence_association3(
            self, influence_association: InfluenceAssociation):
        self._inf_ass3_cb_box.setCurrentText(influence_association)
    # endregion

    # region Private Methods
    def _handle_inf_ass1_index_changed(self, index):
        self.influence_association1_changed.emit(INFLUENCE_ASSOCIATIONS[index])

    def _handle_inf_ass2_index_changed(self, index):
        self.influence_association2_changed.emit(INFLUENCE_ASSOCIATIONS[index])

    def _handle_inf_ass3_index_changed(self, index):
        self.influence_association3_changed.emit(INFLUENCE_ASSOCIATIONS[index])
    # endregion
