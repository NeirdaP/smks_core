"""Skin Tools Module."""
# from smks_core.logging import LOGGER
from qtpy.QtWidgets import QWidget

from smks_core.src.smks_utils.python.properties import ctrl_property


class BendTools(QWidget):
    """Skin Tools."""

    ui_name = 'BendTools'

    default_bend_splits = ctrl_property('default_bend_splits')
    selected_joints = ctrl_property('selected_joints')

    def __init__(self, parent=None):
        """Not yet fully implemented."""
        super().__init__(parent=parent)
