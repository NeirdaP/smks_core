from PySide2.QtCore import Qt
from PySide2.QtWidgets import (QDialog, QVBoxLayout, QLabel, QListWidget,
                               QWidget, QHBoxLayout, QPushButton)

from smks_core.api.shaders_tool.view.shader_list_widget_item import ShaderItem


class Dialog(QDialog):
    def __init__(self, shaders, message='', *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setModal(True)

        self.setLayout(QVBoxLayout())

        # Label
        label = QLabel(message)
        self.layout().addWidget(label)

        self.shaders_list_wid = QListWidget()
        if type(shaders) in (list, tuple):
            for shader in shaders:
                shader_item = ShaderItem(shader)
                self.shaders_list_wid.addItem(shader_item)
        else:
            self.shaders_list_wid.addItem(shaders)
        self.layout().addWidget(self.shaders_list_wid)

        # Buttons
        buttons_widget = QWidget()
        buttons_widget.setLayout(QHBoxLayout())
        self.layout().addWidget(buttons_widget)

        self.accept_button = QPushButton('Ok')
        self.accept_button.clicked.connect(self.ok_button_clicked)

        self.reject_button = QPushButton('Cancel')
        self.reject_button.clicked.connect(self.reject)

        buttons_widget.layout().addWidget(self.accept_button)

    def ok_button_clicked(self):
        # self.close()
        # self.accept
        self.done(self.shaders_list_wid.currentRow())

    def cancel_button_clicked(self):
        self.close()

    def closeEvent(self, event):
        self.done(-1)
        super(Dialog, self).closeEvent(event)
