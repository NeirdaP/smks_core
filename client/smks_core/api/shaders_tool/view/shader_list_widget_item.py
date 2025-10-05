from PySide2.QtWidgets import QListWidgetItem

from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ShaderItem(QListWidgetItem):
    """QListWidgetITem that represents a Maya Shader node"""

    @property
    def icon(self):
        icon = self.shader_icon
        for _ in self.shaded_shapes:
            if _ is self.shape:
                icon = self.shader_icon_y
                # icon.set_color(QtGui.QColor(QtCore.Qt.yellow))
                # icon = self.yellow_icon
        return icon

    def __init__(self, shader: str, *args, **kwargs):

        super().__init__(shader, *args, **kwargs)
        self.shader_icon = SmartIcon('shader')
        self.shader_icon_y = SmartIcon('shader', color='yellow')
        self.assigned_shader_icon = SmartIcon('assigned_shader')
        # self.yellow_icon = sw.SmartIcon('ref_position')
        self.shader = shader
        self.shaded_shapes = []
        self.shape = None

        self.setIcon(self.icon)

    def set_shape(self, shape):
        self.shape = shape
        # self.setIcon(self.yellow_icon)
        self.setIcon(self.icon)
