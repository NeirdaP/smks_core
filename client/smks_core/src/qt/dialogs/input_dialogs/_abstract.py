from qtpy.QtWidgets import QWidget, QInputDialog

from smks_core.src.maya.ui import get_maya_main_window
from smks_core.src.smks_utils.python import check_type


class _MayaInputDialog(QInputDialog):
    def __init__(self, parent: QWidget=None):
        if parent:
            check_type(parent, QWidget, 'parent')
        super().__init__(parent=parent)
        self._maya_window = get_maya_main_window()

    @property
    def maya_window(self):
        return self._maya_window
