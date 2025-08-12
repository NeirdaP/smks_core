# Qtpy
from qtpy.QtWidgets import QVBoxLayout, QLabel

# Core
import smks_core
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.dialogs.maya_widget import MayaWidget

# Maya Tools
import maya_tools


class DevMayaWidget(MayaWidget):
    """DevDialog"""
    ui_name = 'Dev_Maya_Widget'

    def __init__(self):
        super().__init__()

        self.setLayout(QVBoxLayout())
        self.mt_lbl = QLabel(self.maya_tools)
        self.sc_lbl = QLabel(self.smks_core)
        self.layout().addWidget(self.mt_lbl)
        self.layout().addWidget(self.sc_lbl)
        self._update_labels()

    @property
    def maya_tools(self):
        return maya_tools.__file__

    @property
    def smks_core(self):
        return smks_core.__file__

    def _update_labels(self):
        LOGGER.info('Updating labels...')
        for lbl in (self.mt_lbl, self.sc_lbl):
            if 'E:' in lbl.text():
                LOGGER.info('E: has been found')
                lbl.setStyleSheet('QLabel {color: lime; font: bold}')
            elif 'C:' in lbl.text():
                LOGGER.info('C: has been found')
                lbl.setStyleSheet('QLabel {color: yellow; font: bold}')
            else:
                LOGGER.info('Neither E: nor C: has been found')
                lbl.setStyleSheet('QLabel {color: orange; font: bold}')
