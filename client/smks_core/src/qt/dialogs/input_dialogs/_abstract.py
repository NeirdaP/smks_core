from qtpy.QtWidgets import QInputDialog

from smks_core.src.maya.ui import get_maya_main_window


class _MayaInputDialog(QInputDialog):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._maya_window = get_maya_main_window()

    @property
    def maya_window(self):
        return self._maya_window
