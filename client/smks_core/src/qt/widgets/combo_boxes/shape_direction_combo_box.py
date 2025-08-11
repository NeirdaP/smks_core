# Core - Qt
from smks_core.src.qt.widgets.combo_boxes.axis_combo_box import AxisComboBox


class ShapeDirectionComboBox(AxisComboBox):
    """Direction."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def get(self):
        return self.get_axis_vec()
