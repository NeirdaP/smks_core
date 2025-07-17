from PySide2.QtCore import Signal
from qtpy.QtWidgets import QVBoxLayout

from smks_core.src.pymonk.views.blocks.headers._base_header import _BaseHeader


class PycoeurHeader(_BaseHeader):
    """
    Pycoeur asset layout.

    This class inherits from `_AbstractAssetLayout` and provides a simplified
    layout for displaying and interacting with Pycoeur assets.

    **Attributes:**

    * `asset_name_combo_box` ([`QComboBox`]): The combo box that displays the
    list of available assets.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    layout.
    """

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)

        self.layout().addWidget(self.asset_name_combo_box)

    def set_controller(self, controller):
        super().set_controller(controller)
