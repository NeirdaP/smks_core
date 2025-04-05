from typing import Union, Callable

from qtpy.QtCore import Signal
from qtpy.QtGui import QIcon
from qtpy.QtWidgets import QPushButton, QWidget

from smks_core.src.colors.enums import PrefColor
from smks_core.src.logging import LOGGER
from smks_core.src.python.object_types import check_type
from smks_core.src.qt.styles.enums import CssColor
from smks_core.src.qt.styles.style_mixin import StyleMixin
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class SmartButton(StyleMixin, QPushButton):
    """Smart Button."""
    _WIDGET_TYPE = 'QPushButton'

    _icon_color = None

    # General
    _PADDING = 5
    _BACKGROUND_COLOR = f'rgb({PrefColor.MAYA_BUTTON.value})'
    _OUTLINE_WIDTH = None
    _OUTLINE_STYLE = None
    _OUTLINE_COLOR = None
    _RADIUS: int = None
    _TEXT_COLOR = CssColor.TEXT

    # Hover
    _HOVER_BACKGROUND_COLOR = None

    # Checked
    _CHECKED_BACKGROUND_COLOR = None
    _CHECKED_OUTLINE_WIDTH = None
    _CHECKED_OUTLINE_STYLE = None
    _CHECKED_OUTLINE_COLOR = None

    # Marked
    _MARKED_BACKGROUND_COLOR = None
    _MARKED_OUTLINE_WIDTH: int = None
    _MARKED_OUTLINE_STYLE: str = None
    _MARKED_OUTLINE_COLOR = None
    _MARKED_TEXT_COLOR = None

    def __init__(self,
                 icon: Union[QIcon, str]=None,
                 icon_color=None,
                 text: str=None,
                 signal: Signal=None,
                 callback: Callable=None,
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
