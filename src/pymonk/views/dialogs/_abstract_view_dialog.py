from qtpy.QtWidgets import QGridLayout

from smks_core.src.pymonk.views.widgets._mirror_direction_radio_button_layout import (
    _MirrorDirectionRadioButtonLayout)
from smks_core.src.qt.dialogs.maya_dialog import MayaDialog


class _AbstractViewDialog(MayaDialog):
    """
    Abstract view dialog.

    This class provides an abstract base class for view dialogs, which are
    responsible for displaying and interacting with Pymonk assets.

    **Attributes:**

    * `_controller` ([`Controller`]): The controller for this dialog.
    * `menu` ([`QMenu`]): The context menu for this dialog.

    **Methods:**

    * `set_controller`(controller: `Controller`): Sets the controller for this
    dialog.
    * `set_asset_name`(asset_name: str): Sets the asset name for this dialog.
    * `fit_view`(): Fits the view to the current asset.
    * `place_and_open_context_menu`(menu: `QMenu`): Places and opens the
    context menu for this dialog.
    """

    # Make this unique enough if using it to clear previous instance!
    ui_name = '_abstract_view_dialog'
    icon_name = 'pymonk_yellow'

    def __init__(self):
        super().__init__()

        self.mirror_direction_radio_button_layout = (
            _MirrorDirectionRadioButtonLayout())

        self.left_to_right_btn = None
        self.right_to_left_btn = None

        grid_layout = QGridLayout()

        self.setLayout(grid_layout)


    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #

    def closeEvent(self, event):
        """
        Close event handler.

        Does nothing.

        Args:
            event ([`QCloseEvent`]): The close event.
        """
        event.accept()
