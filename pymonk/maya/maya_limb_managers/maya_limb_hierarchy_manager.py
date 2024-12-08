from typing import List, Optional

from maya import cmds

from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_limb_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    is_limb_model, get_limb_model_children, get_maya_limb_model)

from smks_core.python.object_types import check_type


class MayaLimbHierarchyManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """

    def _init_from_model(self):
        pass

    def get_parent_model(self) -> Optional[MayaLimbModel]:
        model = self.limb.model

        check_type(model, MayaLimbModel, 'model')

        parent_relatives = cmds.listRelatives(str(model), type='transform',
                                              p=True)
        if parent_relatives:
            parent_models = [parent for parent in parent_relatives if
                             is_limb_model(parent)]
            if len(parent_models) == 1:
                return get_maya_limb_model(parent_models[0])
            elif len(parent_models) > 1:
                raise IndexError(f'Expected only one parent models for '
                                 f'{model}, got {parent_models}.')

        # Return None explicitly if no valid parent models are found
        return None

    @unlock_limb_model
    def set_parent(self, parent_limb_model: MayaLimbModel):
        return self.limb.model.setParent(parent_limb_model)

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.limb.model))
