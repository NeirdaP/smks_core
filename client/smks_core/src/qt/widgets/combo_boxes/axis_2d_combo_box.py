# Qtpy
from qtpy.QtCore import Signal

# Core - Maths
from smks_core.src.python.maths.constants import ALL_AXES_2D, ALL_AXES_VEC_2D
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.python.maths.vectors.utils import get_axis_from_vector_2d

# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.abstract_axis_combo_box import (
    AbstractAxisComboBox)
from smks_core.src.qt.widgets.combo_boxes.constants import RG_COLORS


class Axis2DComboBox(AbstractAxisComboBox):
    axis_2d_changed = Signal(Vector2)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.axes = ALL_AXES_2D
        self.axes_vec = ALL_AXES_VEC_2D
        self.colors = RG_COLORS * 2
        self.set_items()

        self.currentIndexChanged.connect(self.emit_axis_vec_changed)

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.axis_2d_changed

    def emit_axis_vec_changed(self, index):
        self.axis_2d_changed.emit(self.axes_vec[index])

    def set_current_axis(self, axis_vector: Vector2):
        """
        Set self.currentText from given vector axis ([1, 0] -> 'x')
        Args:
            axis_vector: 2D vector
        """
        axis_from_vector = get_axis_from_vector_2d(axis_vector)
        if axis_from_vector is None:
            axis_from_vector = 'x'
        self.setCurrentText(axis_from_vector.upper())
