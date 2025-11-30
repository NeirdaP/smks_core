from typing import Callable

# Qtpy
from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QPushButton, QWidget

# Core - Utils
from smks_core.src.smks_utils.colors import PrefColor, Color
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Core - Qt
from smks_core.src.qt.styles import CssColorStyle, StyleMixin, get_italic_rich_text
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SmartButton(StyleMixin, QPushButton):
    """Smart Button."""

    def __init__(self,
                 icon: QIcon | str=None,
                 icon_color: str | Color=None,
                 text: str=None,
                 signal: Signal=None,
                 callback: Callable=None,
                 tooltip: str=None,
                 parent: QWidget=None):
        """
        Constructor
        Args:
            icon:
            text:
            parent:
        """
        super().__init__(text=text, parent=parent)
        if icon:
            if isinstance(icon, str):
                if icon_color is None:
                    icon_color = self._icon_color
                icon = SmartIcon(icon, color=icon_color)
            check_type(icon, QIcon, 'icon')
            self.setIcon(icon)

        if signal:
            LOGGER.info(f'Connecting {self.clicked} with signal.emit: '
                        f'{signal}')
            self.clicked.connect(signal.emit)

        if callback:
            self.clicked.connect(callback)

        if tooltip is None:
            tooltip = get_italic_rich_text(self.__class__.__name__)
        self.setToolTip(tooltip)

        self.update_style()


    @property
    def _background_color(self):
        return PrefColor.MAYA_BUTTON.value

    @property
    def _icon_color(self):
        return None

    @property
    def _padding(self):
        return 5

    @property
    def _text_color(self):
        return CssColorStyle.TEXT

    @property
    def _widget_type(self):
        return 'QPushButton'
