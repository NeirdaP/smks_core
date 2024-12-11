from typing import List, Optional

from maya import cmds

from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_limb_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    is_limb_model, get_limb_model_children, get_parent_limb_model)
from smks_core.pymonk.maya.maya_limb_models.get import get_maya_limb_model

from smks_core.python.object_types import check_type


class MayaLimbHierarchyManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """

    def _init_from_model(self):
        pass

    def get_parent_model(self) -> Optional[MayaLimbModel]:
        get_parent_limb_model(self.limb.model)

    @unlock_limb_model
    def set_parent(self, parent_limb_model: MayaLimbModel):
        return self.limb.model.setParent(parent_limb_model)

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.limb.model))
