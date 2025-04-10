from typing import List

from PySide2.QtCore import Signal
from PySide2.QtWidgets import QWidget

from smks_core.src.pymonk.views.widgets.asset_combo_box import \
    AssetComboBox


class _BaseHeader(QWidget):
    """
    Abstract base class for asset layouts.

    This class provides a common interface for asset layouts, which are
    responsible for displaying and interacting with asset data.

    **Attributes:**

    * `controller` ([`Controller`]): The controller for this layout.
    * `models` ([`Model`]): The models for this layout.
    * `asset_name` ([`str`]): The name of the asset that is currently being
    displayed.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    layout.
    * `asset_name_combo_box` ([`QComboBox`]): The combo box that displays the
    list of available assets.
    """
    selected_asset_name_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.asset_name_combo_box = AssetComboBox()
        self.asset_name_combo_box.currentTextChanged.connect(
                self.selected_asset_name_changed.emit)

    def set_asset_namespaces(self, asset_namespaces: List[str]):
        self.asset_name_combo_box.addItems(asset_namespaces)
