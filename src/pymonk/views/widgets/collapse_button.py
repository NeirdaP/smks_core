from enum import Enum
from typing import Callable, Union

from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QWidget, QSizePolicy

from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.views.colors import PymonkColors
from smks_core.src.qt.widgets.buttons.round_buttons import RoundButton
from supa_tools_install import Signal


class CollapseButton(RoundButton):
    _PADDING = 5
    _TEXT_COLOR = PymonkColors.YELLOW.value.name()

    class Glyph(Enum):
        EXPANDED = '◀'
        COLLAPSED = '▶'

    def __init__(self,
                 icon: Union[QIcon, str] = None,
                 icon_color=None,
                 signal: Signal=None,
                 callback: Callable=None,
                 parent: QWidget=None):
        super().__init__(icon=icon, icon_color=icon_color,
                         signal=signal, callback=callback, parent=parent)
        self.update_style()

        expand_policy = QSizePolicy.Expanding
        size_policy = QSizePolicy(expand_policy, expand_policy)
        self.setSizePolicy(size_policy)
        self.set_state(False)

    def set_state(self, state: bool):
        glyph = list(self.Glyph)[state].value
        LOGGER.info(f'glyph: {glyph} (type: {type(glyph)})')
        self.setText(glyph)
