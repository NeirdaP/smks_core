import threading

from smks_core.src.maya.facades.skinning_headless_facade import \
    SkinningHeadlessFacade
from smks_core.src.maya_qt.utils import \
    get_only_skinned_items_and_warn_if_not_all

_lock = threading.Lock()


class SkinningViewFacade(SkinningHeadlessFacade):
    """
    Concern: Provide a simplified interface to import/export skinWeights:

    """
    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            super().__init__()
            self.ui_enabled = True
            self._initialized = True  # Flag to prevent re-init

    # region Properties
    @property
    def selected_skinned_items(self):
        return get_only_skinned_items_and_warn_if_not_all(
                self.selected_deformables)
