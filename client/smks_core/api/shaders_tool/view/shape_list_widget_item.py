from PySide2.QtWidgets import QListWidgetItem

from smks_core.src.pymel.core.nodes.dag.shapes.utils import \
    get_intermediate_state
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ShapeItem(QListWidgetItem):
    """QListWidgetITem that represents a Maya Shape node"""

    @property
    def icon(self):
        if get_intermediate_state(self.shape):
            icon = self.ghost_shape_icon if self.ghost \
                else self.intermediate_shape_icon
        else:
            icon = self.mesh_icon

        for _ in self.assigned_shaders:
            if _ is self.shader:
                if get_intermediate_state(self.shape):
                    icon = self.ghost_shape_icon_y if self.ghost \
                        else self.intermediate_shape_icon_y
                else:
                    icon = self.mesh_icon_y
                # icon = self.yellow_icon
                # icon.set_color(QtGui.QColor(QtCore.Qt.yellow))
        return icon

    def __init__(self, shape: str, *args, **kwargs):

        super().__init__(shape, *args, **kwargs)
        self.mesh_icon = SmartIcon('mesh')
        self.ghost_shape_icon = SmartIcon('ghost_shape')
        self.intermediate_shape_icon = SmartIcon('intermediate_shape')

        self.mesh_icon_y = SmartIcon('mesh', color='yellow')
        self.ghost_shape_icon_y = SmartIcon('ghost_shape', color='yellow')
        self.intermediate_shape_icon_y = SmartIcon('intermediate_shape',
                                                   color='yellow')

        # self.yellow_icon = sw.SmartIcon('ref_position')
        self.shape = shape
        self.intermediate = False
        self.ghost = False
        self.shader = None
        self.assigned_shaders = []
        self.setIcon(self.icon)

    def set_shader(self, shader):
        self.shader = shader
        self.setIcon(self.icon)
