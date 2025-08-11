# Core - Maths
from smks_core.src.python.maths.constants import (OPTIONAL_MIRROR_PLANES,
                                                  OPTIONAL_AXES_VEC)

# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.abstract_axis_combo_box import (
    AbstractAxisComboBox)
from smks_core.src.qt.widgets.combo_boxes.constants import RGB_COLORS


class MirrorPlaneComboBox(AbstractAxisComboBox):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        raise RuntimeError('TMP')
        self.axes = OPTIONAL_MIRROR_PLANES
        self.axes_vec = OPTIONAL_AXES_VEC
        self.colors = list(((0, 0, 0),) + RGB_COLORS)
        self.set_items()
