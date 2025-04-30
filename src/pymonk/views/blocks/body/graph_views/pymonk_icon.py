from qtpy.QtSvg import QGraphicsSvgItem

from supa.resources import get_icon_path_from_name


class PymonkIcon(QGraphicsSvgItem):
    _file_path = get_icon_path_from_name('pymonk_yellow')

    def __init__(self, parent=None):
        super().__init__(fileName=self._file_path, parent=parent)
        self.icon_width = 128
        self.icon_height = 128

        self.icon_offset_x = -2 * self.icon_width
        self.icon_offset_y = -2 * self.icon_height

        self.setPos(self.icon_offset_x, self.icon_offset_y)
        self.setOpacity(.25)
