from qtpy.QtCore import Qt
from qtpy.QtGui import QBrush, QColor
from qtpy.QtWidgets import (QVBoxLayout, QGraphicsRectItem)

from smks_core.src.colors.data_formats import Color
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_node import \
    set_node_shape
from smks_core.src.pymonk.views.blocks.body.graph_views.graphics_view import (
    GraphicsView)
from smks_core.src.pymonk.views.widgets.asset_graphics_scene import (
    AssetGraphicsScene)
from smks_core.src.python.maths.vectors.data_formats import Vector2
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget


class TestWidget(MayaWidget):
    def __init__(self):
        super().__init__()
        # self.scene = QGraphicsScene(self)
        self.scene = AssetGraphicsScene()
        # self.view = QGraphicsView(self.scene, self)
        self.view = GraphicsView(self.scene, self)

        rect = QGraphicsRectItem(0, 0, 100,
                                 50)  # x=0, y=0, width=100, height=50
        rect.setPos(10, 10)  # shift it to position (10,10)
        # rect.setBrush(Qt.green)
        rect.setBrush(QBrush(QColor("lightblue")))
        self.scene.addItem(rect)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.view)
        self.setLayout(main_layout)

        node = self.scene.draw_limb()
        LOGGER.info(f'node: {node}')

        # node settings
        label = 'Test_Limb'
        LOGGER.info(f'setting label: {label}')
        node.set_label(label)  # Capitalize label

        color = Color(50, 100, 150)
        LOGGER.info(f'setting fill_color: {color}')
        node.set_fill_color(color)

        graph_offset = Vector2(5, 5)
        LOGGER.info(f'setting position: {graph_offset}')
        node.set_position(graph_offset)

        LOGGER.info(f'setting node_shape...')
        set_node_shape(node,
                       unit=50,
                       units=Vector2(3, 1),
                       margin=10,
                       corner_radius=10,
                       outline_style=0)

        LOGGER.info(f'self.view.scene: {self.view.scene()}')
        LOGGER.info(f'self.scene.items(): {self.scene.items()}')


def test_graph_node():
    LOGGER.info('Testing graph node...')

    widget = TestWidget()
    widget.setObjectName('my_test_widget')
    widget.setWindowTitle("Test Widget")
    widget.setWindowFlags(Qt.Window)
    widget.resize(300, 200)
    widget.show()

    return widget
