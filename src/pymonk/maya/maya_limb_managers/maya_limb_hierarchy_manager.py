from typing import List, Optional

from smks_core.src.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.maya.maya_limb_models.maya_limb_model_hierarchy import (
    get_limb_model_children, get_parent_limb_model)


class MayaLimbHierarchyManager(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a models)
    """
    def _init_from_model(self):
        pass

    def get_parent_model(self) -> Optional[MayaLimbModel]:
        get_parent_limb_model(self.limb.model)

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.limb.model))
