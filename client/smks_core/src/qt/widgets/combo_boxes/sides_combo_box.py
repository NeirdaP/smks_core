from qtpy.QtCore import Signal

from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.qt.styles.style_mixin import StyleMixin
from smks_core.src.qt.widgets.combo_boxes.abstract_combo_box import (
    AbstractComboBox)
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon
from smks_core.src.smks_utils.linguistics import SideName


class SidesComboBox(StyleMixin, AbstractComboBox):
    side_changed = Signal(SideName)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.sides = DEFAULT_NAMING_CONVENTION.valid_sides
        self.set_items()

        self.currentIndexChanged.connect(self._emit_side_changed)

    @property
    def _widget_type(self):
        return 'QComboBox'

    @property
    def _radius(self):
        return None

    @property
    def _padding(self) -> int:
        return 0

    @property
    def main_signal(self) -> Signal:
        """Get the main signal for this widget"""
        return self.side_changed

    @staticmethod
    def get_icon(side):
        return SmartIcon(side)

    def set_items(self):
        for side in self.sides:
            if side is None:
                self.addItem(self.get_icon('None'), 'None')
            else:
                side_name = side.name.lower()
                self.addItem(self.get_icon(side_name), side_name.capitalize())

    def get(self):
        if self.currentText() == 'None':
            return None
        else:
            return self.currentText().lower()

    # region Private Methods
    def _emit_side_changed(self, index):
        self.side_changed.emit(SideName(self.sides[index]))
    # endregion
