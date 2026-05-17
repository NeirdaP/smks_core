from PySide2.QtCore import Qt
from PySide2.QtWidgets import (QComboBox, QLabel, QVBoxLayout, QGridLayout,
                               QGroupBox)

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.core.animation import (IN_TAN_TYPES, OUT_TAN_TYPES)
from smks_core.src.maya.core.animation.utils import set_default_tangent
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class TangentWidget(QGroupBox):

    def __init__(self, model, parent=None):
        super().__init__(parent)

        self.model = model

        self.setTitle('Default Tangent Type')

        layout = QVBoxLayout()

        grid_layout = QGridLayout()

        settings = (
            (self.set_default_in_trangents, IN_TAN_TYPES),
            (self.set_default_out_trangents, OUT_TAN_TYPES),
        )
        i = 0
        combo_boxes = []
        for callback, modes in settings:
            name_parts = callback.__name__.split('_')
            q_label = QLabel(name_parts[2].capitalize())
            q_label.setAlignment(Qt.AlignCenter)
            combo_box = QComboBox()
            for mode in modes:
                # icon_path = ressources_manager.get_icon_path(
                #     '{}Tangent'.format(mode))
                # pixmap = QtGui.QPixmap(icon_path)
                # icon = QtGui.QIcon(pixmap)
                icon = SmartIcon('{}Tangent'.format(mode))
                combo_box.addItem(icon, mode.capitalize())
            combo_box.activated.connect(callback)
            grid_layout.addWidget(q_label, 0, i)
            grid_layout.addWidget(combo_box, 1, i)
            i += 1
            combo_boxes.append(combo_box)
        self.in_combo_box, self.out_combo_box = combo_boxes

        layout.addLayout(grid_layout)

        self.setLayout(layout)

    @staticmethod
    def tangent_combo_box_activated(index):
        logger = LOGGER.getLogger('maya_tools.py_tools')

        logger.debug('index: {}'.format(index))

    def set_default_in_trangents(self):
        tangent_type = IN_TAN_TYPES[
            self.in_combo_box.currentIndex()]
        set_default_tangent(tangent_mode='in', tangent_type=tangent_type)

    def set_default_out_trangents(self):
        tangent_type = OUT_TAN_TYPES[
            self.out_combo_box.currentIndex()]
        set_default_tangent(tangent_mode='out', tangent_type=tangent_type)
