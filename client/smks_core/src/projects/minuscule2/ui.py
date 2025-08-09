from smks_core.src.logging.singletons import LOGGER

from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QGridLayout, QGroupBox, QLabel, QLineEdit,
                            QPushButton, QVBoxLayout)
from qtpy.QtGui import QMessageBox

from smks_core.src.maya.nodes.attributes.copy import copy_attributes
from smks_core.src.projects.minuscule2.eye_shader import (
    constrain_locators,
    create_locators_from_attributes, apply_cgfx_shader, create_shader_anim,
    connect_shader_anim_to_shader,
    connect_shader_attributes_to_item_attributes,
    update_shader_anim_from_eye_geo_attributes, )
from smks_core.src.qt.dialogs.maya_dialog import MayaWidget
from smks_core.src.projects.minuscule2 import eye_shader


class Ui(MayaWidget):
    def __init__(self):
        super().__init__()

        grid = QGridLayout()
        grid.addWidget(self.user_input_interface(), 0, 0)
        grid.addWidget(self.eye_shader_interface(), 1, 0)
        self.setLayout(grid)
        self.debug = 1

        self.setWindowTitle("Minuscule 2 Tools")
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

    def _init_logger(self, function_name):
        logger = LOGGER.getLogger(''.join([__name__, function_name]))
        return logger

    def _display_message(self, message):
        logger = self._init_logger()
        logger.debug(message)
        msg_box = QMessageBox()
        msg_box.addButton(QMessageBox.Ok)
        msg_box.setWindowTitle('Error')
        msg_box.setText(message)
        msg_box.exec_()

    def create_locators_from_attributes(self):
        self.locators = create_locators_from_attributes(self.get_eye_geo())

    def constraint_locators(self):
        constrain_locators(self.locators, self.get_eye_anim(),
                           self.get_head_anim())

    def apply_cgfx_shader(self):
        shader = apply_cgfx_shader(self.get_eye_geo())
        self.shader_line.setText(shader)

    def create_shader_anim(self):
        shader_anim = create_shader_anim(self.get_eye_anim())
        self.shader_anim_line.setText(shader_anim)

    def copy_attributes(self):
        copy_attributes(self.get_eye_geo(), self.get_shader_anim(),
                        copy_value=True)

    def connect_shader_anim_to_shader(self):
        connect_shader_anim_to_shader(self.get_shader_anim(), self.get_shader())

    def connect_locators_to_shader_attributes(self):
        eye_shader.connect_locators_to_shader_attributes(self.locators,
                                                         self.get_shader())

    def connect_shader_attributes_to_item_attributes(self):
        connect_shader_attributes_to_item_attributes(self.get_shader(),
                                                     self.get_eye_geo())

    def update_shader_anim_from_eye_geo_attributes(self):
        logger = self._init_logger('update_shader_anim_from_eye_geo_attributes')
        update_shader_anim_from_eye_geo_attributes(self.get_shader_anim(),
                                                   self.get_eye_geo())
        return logger

    def fill_eye_geo(self):
        self.eye_geo_line.setText(self.read_maya_last_selected())

    def fill_eye_anim(self):
        self.eye_anim_line.setText(self.read_maya_last_selected())

    def fill_head_anim(self):
        self.head_anim_line.setText(self.read_maya_last_selected())

    def fill_shader_anim(self):
        self.shader_anim_line.setText(self.read_maya_last_selected())

    def fill_shader(self):
        self.shader_line.setText(self.read_maya_last_selected())

    def get_eye_geo(self):
        return self.eye_geo_line.displayText()

    def get_eye_anim(self):
        return self.eye_anim_line.displayText()

    def get_head_anim(self):
        return self.head_anim_line.displayText()

    def get_shader_anim(self):
        return self.shader_anim_line.displayText()

    def get_shader(self):
        return self.shader_line.displayText()

    def user_input_interface(self):
        groupBox = QGroupBox("User Inputs")

        eye_geo_label = QLabel('eye_geo')
        eye_anim_label = QLabel('eye_anim')
        head_anim_label = QLabel('head_anim')
        shader_label = QLabel('shader')
        shader_anim_label = QLabel('shader_anim')

        self.eye_geo_line = QLineEdit()
        self.eye_anim_line = QLineEdit()
        self.head_anim_line = QLineEdit()
        self.shader_line = QLineEdit()
        self.shader_anim_line = QLineEdit()

        eye_geo_button = QPushButton('add selected')
        eye_anim_button = QPushButton('add selected')
        head_anim_button = QPushButton('add selected')
        shader_button = QPushButton('add selected')
        shader_anim_button = QPushButton('add selected')

        eye_geo_button.clicked.connect(self.fill_eye_geo)
        eye_anim_button.clicked.connect(self.fill_eye_anim)
        head_anim_button.clicked.connect(self.fill_head_anim)
        shader_button.clicked.connect(self.fill_shader)
        shader_anim_button.clicked.connect(self.fill_shader_anim)

        grid = QGridLayout()
        # eye _geo
        grid.addWidget(eye_geo_label, 0, 0)
        grid.addWidget(self.eye_geo_line, 0, 1)
        grid.addWidget(eye_geo_button, 0, 2)
        # eye_anim
        grid.addWidget(eye_anim_label, 1, 0)
        grid.addWidget(self.eye_anim_line, 1, 1)
        grid.addWidget(eye_anim_button, 1, 2)
        # head_anim
        grid.addWidget(head_anim_label, 2, 0)
        grid.addWidget(self.head_anim_line, 2, 1)
        grid.addWidget(head_anim_button, 2, 2)
        # shader
        grid.addWidget(shader_label, 3, 0)
        grid.addWidget(self.shader_line, 3, 1)
        grid.addWidget(shader_button, 3, 2)
        groupBox.setLayout(grid)
        # shader_anim
        grid.addWidget(shader_anim_label, 4, 0)
        grid.addWidget(self.shader_anim_line, 4, 1)
        grid.addWidget(shader_anim_button, 4, 2)

        return groupBox

    def eye_shader_interface(self):
        groupBox = QGroupBox("Eye Shader Tools")

        create_locators_from_attributes_button = QPushButton(
            "create_locators_from_attributes")
        create_locators_from_attributes_button.clicked.connect(
            self.create_locators_from_attributes)

        constraint_locators_button = QPushButton("constraint_locators")
        constraint_locators_button.clicked.connect(self.constraint_locators)

        apply_cgfx_shader_button = QPushButton("apply_cgfx_shader")
        apply_cgfx_shader_button.clicked.connect(self.apply_cgfx_shader)

        create_shader_anim_button = QPushButton("create_shader_anim")
        create_shader_anim_button.clicked.connect(self.create_shader_anim)

        copy_attributes_button = QPushButton("copy_attributes")
        copy_attributes_button.clicked.connect(self.copy_attributes)

        connect_shader_anim_to_shader_button = QPushButton(
            "connect_shader_anim_to_shader")
        connect_shader_anim_to_shader_button.clicked.connect(
            self.connect_shader_anim_to_shader)

        connect_locators_to_shader_attributes_button = QPushButton(
            "connect_locators_to_shader_attributes")
        connect_locators_to_shader_attributes_button.clicked.connect(
            self.connect_locators_to_shader_attributes)

        connect_shader_attrs_to_item_attrs_button = QPushButton(
            "connect_shader_attributes_to_item_attributes")
        connect_shader_attrs_to_item_attrs_button.clicked.connect(
            self.connect_shader_attributes_to_item_attributes)

        update_shader_anim_from_eye_geo_attributes_button = QPushButton(
            "update_shader_anim_from_eye_geo_attributes")
        update_shader_anim_from_eye_geo_attributes_button.clicked.connect(
            self.update_shader_anim_from_eye_geo_attributes)

        vbox = QVBoxLayout()
        vbox.addWidget(create_locators_from_attributes_button)
        vbox.addWidget(constraint_locators_button)
        vbox.addWidget(apply_cgfx_shader_button)
        vbox.addWidget(create_shader_anim_button)
        vbox.addWidget(copy_attributes_button)
        vbox.addWidget(connect_shader_anim_to_shader_button)
        vbox.addWidget(connect_locators_to_shader_attributes_button)
        vbox.addWidget(connect_shader_attrs_to_item_attrs_button)
        vbox.addWidget(update_shader_anim_from_eye_geo_attributes_button)
        vbox.addStretch(1)
        groupBox.setLayout(vbox)

        return groupBox
