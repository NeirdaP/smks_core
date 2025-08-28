# Qtpy
from qtpy.QtCore import Signal

# Core - Maths
from smks_core.src.maths.constants import ALL_AXES, ALL_AXES_VEC
from smks_core.src.maths.vectors.data_formats import Vector3

# Core - Qt
from smks_core.src.qt.blocks.layouts._combo_menu_layout import ComboMenuLayout
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class _AxisComboMenuLayout(ComboMenuLayout):
    """Transform Type"""
    value_changed = Signal(Vector3)

    _menu_name = 'Axis'
    _tooltip = 'Choose axis'

    def __init__(self, label=False):
        super().__init__(label=label)
        self._items = tuple(ALL_AXES)
        self._typed_items = ALL_AXES_VEC
        self._axes_vec = tuple(ALL_AXES_VEC)
        self.set_items()
        # self.initialize(0)  # not supported anymore?

    @staticmethod
    def get_icon(_type):
        return SmartIcon(_type.replace('-', 'minus_'))
