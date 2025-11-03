from smks_core.src.maya.ui import (
    activate_selection_order_tracking_and_display_message)


class MayaSelectionOrderFacade:
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    def __init__(self):
        super().__init__()
        self.ordered = False

    # region Public Methods
    def track_select_order(self):
        activate_selection_order_tracking_and_display_message()
        self.ordered = True
    # endregion
