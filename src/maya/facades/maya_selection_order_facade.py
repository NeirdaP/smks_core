from smks_core.src.maya.selection.cmds import track_select_order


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
        track_select_order()
        self.ordered = True
    # endregion
