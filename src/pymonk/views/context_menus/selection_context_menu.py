from qtpy.QtWidgets import  QProxyStyle, QStyle
from smks_core.src.qt.widgets.context_menu import ContextMenu
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

CUSTOM_ICON_SIZE = 32


class CustomIconSizeProxyStyle(QProxyStyle):
    def pixelMetric(self, metric, option, widget=None, *args, **kwargs):
        if metric == QStyle.PM_SmallIconSize:
            return CUSTOM_ICON_SIZE
        else:
            return QProxyStyle.pixelMetric(self, metric, option, widget)


class SelectContextMenu(ContextMenu):
    def __init__(self, items, color=None, parent=None):
        super().__init__(parent=parent)
        self._items = items
        self.setStyle(CustomIconSizeProxyStyle())

        q_palette = self.palette()
        q_brush = q_palette.background()
        q_color = q_brush.color()
        hex_color = q_color.name()

        for item in self.items:
            icon = SmartIcon(item, color=None)
            self.addAction(icon, item)
        self.setStyleSheet(
            '''
            QMenu {border: none; margin: 5px; background: %r;}
            QMenu:hover {}
            ''' % hex_color
        )

    @property
    def items(self):
        return self._items
