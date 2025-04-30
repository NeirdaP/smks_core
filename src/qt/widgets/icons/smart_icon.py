from qtpy.QtCore import Qt
from qtpy.QtGui import QIcon, QColor, QPixmap

from smks_core.src.logging import LOGGER
from smks_core.src.python.object_types import check_type
from supa.resources import get_icon_path_from_name, MissingResourceError


class SmartIcon(QIcon):
    """Smart Icon."""
    def __init__(self, icon_name: str, color=None, parent=None):
        """Constructor."""
        try:
            check_type(icon_name, str, 'icon_name')
            path = self.get_icon_path(icon_name)
            self.base_pixmap = QPixmap(path)
        except MissingResourceError:
            LOGGER.warning(f'Missing resource: {icon_name}')
            self.base_pixmap = None
            path = None

        super().__init__(path, parent=parent)
        if color and self.base_pixmap:
            self.set_color(color_name=color)

    @staticmethod
    def get_icon_path(icon_name: str):
        """Get Icon File Path from given Name."""
        if not icon_name:
            raise ValueError(f'Expected an icon name, got: {icon_name}.')
        check_type(icon_name, str, 'icon_name')
        if icon_name[0] == '_':
            icon_name = icon_name[1:]
        icon_path = get_icon_path_from_name(icon_name)
        return icon_path

    def set_color(self, q_color=None, color_name=None):
        pixmap = self.base_pixmap
        mask = pixmap.createMaskFromColor(QColor('transparent'),
                                          Qt.MaskInColor)

        if q_color is None:
            q_color = QColor(color_name)

        pixmap.fill(q_color)
        pixmap.setMask(mask)
        self.swap(QIcon(pixmap))
