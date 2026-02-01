import os

from smks_core.src.smks_utils.logging import LOGGER
from qtpy import QtGui, QtWidgets, QtCore

from smks_core.src.maya.hierarchy import MayaItem
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.widgets.maya_widget import MayaWidget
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


class SetupUi(MayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Entomon_Setup_Ui'

    def __init__(self):
        # Delete any previous instances that is detected.
        # (Do this before parenting self to main window!)
        super().__init__()

        # Setup window's properties
        LOGGER.debug('Setting Window Flags...')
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


    # QPushButton clicked callbacks
    def character_tests_button_pushed(self):
        # reload(tests)
        tests.run_tests()

    def export_face_config_button_pushed(self):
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
                LOGGER.warning("Export cancelled by User.")

        if save:
            root_instance.export_xform()

    def import_face_config_button_pushed(self):
        root_instance = MayaItem('face_anim_root')
        root_instance.import_xform()
        root_instance.apply_xform()

    # Show window with docking ability
    def run(self, dockable=True):
        self.show(dockable=dockable)
