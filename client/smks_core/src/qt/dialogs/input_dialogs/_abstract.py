from qtpy.QtWidgets import QInputDialog, QMainWindow
try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance
from maya.OpenMayaUI import MQtUtil


class _MayaInputDialog(QInputDialog):
    def __init__(self, parent=None):
        super().__init__(parent=parent)

    @property
    def maya_window(self):
        maya_main_window_ptr = MQtUtil.mainWindow()

        self._maya_window = wrapInstance(int(maya_main_window_ptr),
                                         QMainWindow)
        # Important that it's QMainWindow, and not QWidget/QDialog
        return self._maya_window
