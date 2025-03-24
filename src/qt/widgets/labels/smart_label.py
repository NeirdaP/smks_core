from qtpy.QtWidgets import QLabel

from smks_core.src.logging import LOGGER
from smks_core.src.qt.styles.enums import CssColor
from smks_core.src.qt.styles.style_mixin import StyleMixin


class SmartLabel(StyleMixin, QLabel):
    _WIDGET_TYPE = 'QLabel'

    _TEXT_COLOR = CssColor.TEXT
    _MARKED_TEXT_COLOR = CssColor.TEXT_MARKED

    # def __init__(self, parent=None):
    #     super().__init__(parent=parent)

    def setStyleSheet(self, styleSheet):
        LOGGER.info('styleSheet:')
        LOGGER.info(styleSheet)
        super().setStyleSheet(styleSheet)
