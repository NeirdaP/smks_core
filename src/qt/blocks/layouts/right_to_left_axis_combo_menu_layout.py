from smks_core.src.qt.blocks.layouts._axis_combo_menu_layout import (
    _AxisComboMenuLayout)


class RightToLeftAxisComboMenuLayout(_AxisComboMenuLayout):
    """Auto Up Axis"""
    _menu_name = 'Right -> Left Axis'
    _tooltip = ('Local Axis of the Lattice transform that points from the '
               'wanted Left Side, to the wanted Right Side.')
