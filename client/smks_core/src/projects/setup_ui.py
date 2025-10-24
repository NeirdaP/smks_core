# Standard Libraries
import os

# Qtpy
from qtpy import QtGui, QtWidgets, QtCore

# Maya
import maya
import maya.OpenMayaUI as omui
from shiboken import wrapInstance
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

# Core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.hierarchy import MayaItem
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.projects.entomon import tests


ICON_PATH = os.path.join(
    'L:',
    os.path.sep,
    'SCRIPTBANK',
    'Maya',
    'SetupLIB',
    '_icons',)

EXPORT_ICON_PATH = os.path.join(
    ICON_PATH,
    'export_icon.png')

IMPORT_ICON_PATH = os.path.join(
    ICON_PATH,
    'import_icon.png')

TEST_ICON_PATH = os.path.join(
    ICON_PATH,
    'query_icon.png')


class SetupUi(MayaQWidgetDockableMixin, QtWidgets.QDialog):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Entomon_Setup_Ui'

    def __init__(self, parent=None):
        logger = LOGGER.getLogger('maya_tools')

        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        self.delete_instances()

        super(SetupUi, self).__init__(parent=parent)

        # Setup window's properties
        self.logger.debug('Setting Window Flags...')
        self.setWindowFlags(QtCore.Qt.Window)
        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        self.resize(10, 10)

        layout = QtWidgets.QVBoxLayout()

        buttons = (
            (
                TEST_ICON_PATH, 'Run Character Tests',
                self.character_tests_button_pushed),
            (
                EXPORT_ICON_PATH, 'Export Face Config',
                self.export_face_config_button_pushed),
            (
                IMPORT_ICON_PATH, 'Import Face Config',
                self.import_face_config_button_pushed),
        )
        for icon_path, label, callback in buttons:
            button = QtWidgets.QPushButton(QtGui.QIcon(icon_path), label)
            button.clicked.connect(callback)
            layout.addWidget(button)

        self.setLayout(layout)

    # If it's floating or docked, this will run and delete it self when it
    # closes.
    # You can choose not to delete it here so that you can still re-open it
    # through the right-click menu, but do disable any callbacks/timers that
    # will eat memory.
    def dockCloseEventTriggered(self):
        self.delete_instances()

    # Delete any instances of this class
    def delete_instances(self):
        self.logger.debug('delete_instances')
        mayaMainWindowPtr = maya.OpenMayaUI.MQtUtil.mainWindow()

        # Important that it's QMainWindow, and not QWidget/QDialog
        mayaMainWindow = wrapInstance(
            int(mayaMainWindowPtr), QtWidgets.QMainWindow)

        # Go through main window's children to find any previous instances
        for obj in mayaMainWindow.children():
            if type(obj) == maya.app.general.mayaMixin.MayaQDockWidget:

                # Alternatively we can check with this, but it will fail if
                # we re-evaluate the class
                # if obj.widget().__class__ == self.__class__:

                # Compare object names
                if obj.widget().objectName() == self.__class__.ui_name:
                    # If they share the same name then remove it
                    self.logger.debug('Deleting instance {0}\n\n'.format(obj))

                    # This will remove from right-click menu, but won't
                    # actually delete it! ( still under mainWindow.children() )
                    mayaMainWindow.removeDockWidget(obj)
                    # Delete it for good
                    obj.setParent(None)
                    obj.deleteLater()

    @staticmethod
    def maya_main_window():
        main_window_ptr = omui.MQtUtil.mainWindow()
        return wrapInstance(int(main_window_ptr), QtWidgets.QWidget)

    # QPushButton clicked callbacks
    def character_tests_button_pushed(self):
        self.logger.debug('character_tests_button_pushed')
        # reload(tests)
        tests.run_tests()

    def export_face_config_button_pushed(self):
        self.logger.debug('export_face_config_button_pushed')
        root_instance = MayaItem('face_anim_root')

        # Save config as a json file
        save = 1
        file_path = root_instance.get_export_path()
        if os.path.isfile(file_path):
            self.confirm_dialog = RoundedConfirmDialog(
                "destination_file_path already exists:"
                "\n{}"
                "\n\nDo you want to override it?"
                .format(file_path))

            override = self.confirm_dialog.exec_()
            if not override:
                save = 0
                self.logger.warning("Export cancelled by User.")

        if save:
            root_instance.export_xform()

    def import_face_config_button_pushed(self):
        self.logger.debug('import_face_config_button_pushed')
        root_instance = MayaItem('face_anim_root')
        root_instance.import_xform()
        root_instance.apply_xform()

    # Show window with docking ability
    def run(self, dockable=True):
        self.logger.debug('run')
        self.show(dockable=dockable)
