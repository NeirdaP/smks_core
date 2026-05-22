from __future__ import annotations

from qtpy.QtWidgets import QWidget
from qtpy.QtCore import Qt
from qtpy.QtGui import QIcon, QColor, QPixmap

from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type
from smks_core.src.resources import (MissingResourceError,
                                     get_icon_path_from_name)


class SmartIcon(QIcon):
    """Smart Icon."""
    def __init__(self,
                 icon_name: str,
                 color: Color | str=None,
                 parent: QWidget=None):
        """Constructor."""
        try:
            check_type(icon_name, str, 'icon_name')
            path = self.get_icon_path(icon_name)
            self.base_pixmap = QPixmap(path)
        except MissingResourceError:
            # LOGGER.warning(f'Missing resource: {icon_name}')
            print(f"[!] Missing resource: {icon_name}")
            self.base_pixmap = None
            path = None

        super().__init__(path, parent=parent)
        if color and self.base_pixmap:
            if isinstance(color, Color):
                self.set_color(color=color)
            elif isinstance(color, str):
                self.set_color(color_name=color)
            else:
                raise TypeError(f'Expected either Color or str, '
                                f'got: {color} of type: {type(color)}.')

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

    def set_color(self, color: Color=None, color_name: str=None):
        if color:
            check_type(color, Color, 'color')
        if color_name:
            check_type(color_name, str, 'color_name')

        if color and color_name:
            raise ValueError(f'Expected either color or color_name, '
                             f'got: {color} and {color_name}.')
        pixmap = self.base_pixmap
        mask = pixmap.createMaskFromColor(QColor('transparent'),
                                          Qt.MaskInColor)

        if color is None and color_name:
            q_color = QColor(color_name)
        else:
            q_color = QColor(*color.as_int)

        pixmap.fill(q_color)
        pixmap.setMask(mask)
        self.swap(QIcon(pixmap))
