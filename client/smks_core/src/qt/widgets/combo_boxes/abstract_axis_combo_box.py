# Standard Libraries
from typing import Optional

# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtGui import QPixmap, QColor, QIcon

# Core - Python
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.maths.vectors.utils import get_axis_from_vector

# Core - Qt
from smks_core.src.qt.styles.enums import CssCorner
from smks_core.src.qt.styles.style_mixin import StyleMixin
from smks_core.src.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)


class AbstractAxisComboBox(StyleMixin, AbstractComboBox):
    axis_vec_changed = Signal(Vector3)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._marked = False

        self.axes = []
        self.axes_vec = []
        self.colors = []

        self.currentIndexChanged.connect(self.emit_axis_vec_changed)
        self.update_style()

    @property
    def _widget_type(self):
        return 'QComboBox'

    @property
    def _padding(self) -> Optional[int]:
        return 0

    @property
    def _radius(self) -> Optional[CssCorner]:
        return 0


    @property
    def main_signal(self):
        """Get the main signal for this widget"""
        return self.axis_vec_changed

    def set_marked(self, marked: bool):
        super().set_marked(marked)
        self._marked = marked
        self.setCurrentIndex(-1)

    def emit_axis_vec_changed(self, index):
        self.axis_vec_changed.emit(self.axes_vec[index])



    def set_items(self):
        self.items = list(self.axes)

        for item, color in zip(self.items, self.colors):
            pixmap = QPixmap(8, 5)
            q_color = QColor(*color)
            pixmap.fill(q_color)

            icon = QIcon(pixmap)

            self.addItem(icon, item.upper())


    def get_axis_str(self):
        return self.currentText()

    def get_axis_vec(self):
        index = self.axes.index(self.currentText().lower())
        return self.axes_vec[index]

    def set_current_axis(self, axis_vector):
        """
        Set self.currentText from given vector axis ([1, 0, 0] -> 'x')
        :param axis_vector: 3D vector
        :type axis_vector: tuple, list
        """
        axis_from_vector = get_axis_from_vector(axis_vector)
        self.setCurrentText(axis_from_vector.upper())
