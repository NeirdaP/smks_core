# Qtpy
from qtpy.QtCore import Qt
from qtpy.QtGui import QBrush, QColor
from qtpy.QtWidgets import (QWidget, QGraphicsScene, QGraphicsView,
                               QGraphicsRectItem, QVBoxLayout)

# Core
from smks_core.src.maya.ui.panels import get_maya_main_window



class GraphicsViewWidget(QWidget):
    def __init__(self, parent=None):
        super(GraphicsViewWidget, self).__init__(parent)

        self.scene = QGraphicsScene(self)
        self.view = QGraphicsView(self.scene, self)

        # Create a rectangle item (x, y, width, height)
        rect = QGraphicsRectItem(0, 0, 100, 50)
        rect.setBrush(QBrush(QColor("lightblue")))
        self.scene.addItem(rect)

        layout = QVBoxLayout(self)
        layout.addWidget(self.view)
        self.setLayout(layout)


def show_graphics_view():
    main_win = get_maya_main_window()

    # Check if window already exists and delete
    for widget in main_win.findChildren(QWidget):
        if widget.objectName() == "MyGraphicsViewWindow":
            widget.setParent(None)
            widget.deleteLater()

    # Create the widget and set it as a dockable window
    widget = GraphicsViewWidget(parent=main_win)
    widget.setObjectName("MyGraphicsViewWindow")
    widget.setWindowTitle("QtPy QGraphicsScene Example")

    # Show as a standalone window inside Maya
    widget.setWindowFlags(Qt.Window)
    widget.resize(300, 200)
    widget.show()
