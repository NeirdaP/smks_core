from qtpy import QtWidgets, QtGui, QtCore

from smks_core.src.maya.ui.panels import get_maya_main_window


class GraphicsViewWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super(GraphicsViewWidget, self).__init__(parent)

        self.scene = QtWidgets.QGraphicsScene(self)
        self.view = QtWidgets.QGraphicsView(self.scene, self)

        # Create a rectangle item (x, y, width, height)
        rect = QtWidgets.QGraphicsRectItem(0, 0, 100, 50)
        rect.setBrush(QtGui.QBrush(QtGui.QColor("lightblue")))
        self.scene.addItem(rect)

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.view)
        self.setLayout(layout)


def show_graphics_view():
    main_win = get_maya_main_window()

    # Check if window already exists and delete
    for widget in main_win.findChildren(QtWidgets.QWidget):
        if widget.objectName() == "MyGraphicsViewWindow":
            widget.setParent(None)
            widget.deleteLater()

    # Create the widget and set it as a dockable window
    widget = GraphicsViewWidget(parent=main_win)
    widget.setObjectName("MyGraphicsViewWindow")
    widget.setWindowTitle("QtPy QGraphicsScene Example")

    # Show as a standalone window inside Maya
    widget.setWindowFlags(QtCore.Qt.Window)
    widget.resize(300, 200)
    widget.show()
