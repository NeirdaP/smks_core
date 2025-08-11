# Core - Maths
from smks_core.src.python.maths.constants import ALL_AXES, ALL_AXES_VEC

# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.abstract_axis_combo_box import (
    AbstractAxisComboBox)
from smks_core.src.qt.widgets.combo_boxes.constants import RGB_COLORS


class OptionalAxisComboBox(AbstractAxisComboBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.axes = ['none'] + list(ALL_AXES)
        self.axes_vec = [()] + list(ALL_AXES_VEC)
        self.colors = list(((0, 0, 0),) + RGB_COLORS + RGB_COLORS)
        self.set_items()
