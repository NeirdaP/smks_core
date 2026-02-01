# Qtpy
from qtpy.QtWidgets import QVBoxLayout, QLabel

# Core
import smks_core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.qt.widgets.maya_widget import MayaWidget

# Pymonk
import pymonk

# Maya Tools
import maya_tools


class DevMayaWidget(MayaWidget):
    """DevDialog"""
    ui_name = 'Dev_Maya_Widget'

    def __init__(self):
        super().__init__()

        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        LOGGER.info('Updating labels...')
        for repo in (maya_tools, smks_core, pymonk):
            label = QLabel(repo.__file__)
            main_layout.addWidget(label)
            self._update_label(label)

        main_layout.addStretch(1)

    @staticmethod
    def _update_label(label: QLabel):
        if 'E:' in label.text():
            LOGGER.info('E: has been found')
            label.setStyleSheet('QLabel {color: lime; font: bold}')
        elif 'C:' in label.text():
            LOGGER.info('C: has been found')
            label.setStyleSheet('QLabel {color: yellow; font: bold}')
        else:
            LOGGER.info('Neither E: nor C: has been found')
            label.setStyleSheet('QLabel {color: orange; font: bold}')
