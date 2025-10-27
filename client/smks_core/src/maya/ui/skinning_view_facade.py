import threading

from smks_core.src.maya.facades.skinning_headless_facade import (
    SkinningHeadlessFacade)

from smks_core.src.pipe.api import (
    get_asset_task_skinning_data_directory_from_pipe)
from smks_core.src.pipe.enums import TaskType

# Local imports
from .skinning_utils import get_only_skinned_items_and_warn_if_not_all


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

    def restore_skin_weights(self):
        """
        If a non-empty all_skin_set has geometry members, tries to import
        saves skin weights on them.
        """
        skin_data_directory = get_asset_task_skinning_data_directory_from_pipe(
                TaskType.RIG)

        all_skin_set_members = self.all_skin_set_members
        if not all_skin_set_members:
            return

        amount = len(all_skin_set_members)
        print(f'Restoring skin weights on {amount} geometries.')
        try:
            self.import_skin_weight_on_items(all_skin_set_members,
                                             skin_data_directory)
        except Exception as e:
            print(str(e))
        finally:
            print('Successfully restored skin weights.')
