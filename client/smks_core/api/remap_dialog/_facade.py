from smks_core.src.exceptions import MissingInfluencesError

from smks_core.api.remap_dialog._controller import (
    RemapDialogController)
from smks_core.api.remap_dialog._dialog import (
    RemapInfluencesDialog)
from smks_core.api.remap_dialog._model import RemapModel


class RemapFacade:
    def __init__(self,
                 missing_influences_error: MissingInfluencesError) -> dict:
        """
        Cast a RemapDialogController to help user define a remap table
        for missing skinning influences to match missing joints with existing
        joints from the scene through a QDialog.
        Args:
            missing_influences_error: exception instance with a
            missing_influences attribute and a message.
    
        Returns:
            Remap dict
    
        Raises:
            MissingInfluencesError: if no remap_dict can be acquired from user.
    
        """
        missing_influences = missing_influences_error.missing_influences
        model = RemapModel(missing_influences)
        view = RemapInfluencesDialog()
        self._remap_controller = RemapDialogController(model, view)

    def remap_missing_influences(self):
        return self._remap_controller.get_remap_dict_from_user()
