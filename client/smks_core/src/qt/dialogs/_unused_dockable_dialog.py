"""Dockable Ui Module."""
# Core - Qt
from smks_core.src.qt.utils import get_wrap_instance

# 1. Handle Shiboken (for wrapInstance)
wrapInstance = get_wrap_instance()

from qtpy.QtWidgets import QMainWindow, QDialog
from maya.OpenMayaUI import MQtUtil


class DockableDialog(QDialog):
    """Dockable Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'smart_dialogs'

    def __init__(self, parent=None):
        """
        Constructor.

        Delete any previous instances that is detected.
        (Do this before parenting self to main window!)
        """
        self._maya_window = None
        self.delete_instances()

        super(DockableDialog, self).__init__(parent=parent or self.maya_window)

        # Setup window's properties
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        self.resize(10, 10)

    @property
    def maya_window(self):
        maya_main_window_ptr = MQtUtil.mainWindow()

        self._maya_window = wrapInstance(int(maya_main_window_ptr),
                                         QMainWindow)
        # Important that it's QMainWindow, and not QWidget/QDialog
        return self._maya_window

    def closeEvent(self, event):
        """
        Sub-Classed closeEvent.

        If it's floating or docked, this will run and delete it self when it
        closes.
        You can choose not to delete it here so that you can still re-open it
        through the right-click menu, but do disable any callbacks/timers that
        will eat memory.
        """
        self.delete_instances()

    def delete_instances(self):
        """Delete any instances of this class."""
        # Go through main window's children to find any previous instances
        for obj in self.maya_window.children():
            if obj.objectName() == self.__class__.ui_name:
                # Compare object names
                # If they share the same name then remove it
                # Delete it for good
                obj.close()
                obj.setParent(None)
                obj.deleteLater()
