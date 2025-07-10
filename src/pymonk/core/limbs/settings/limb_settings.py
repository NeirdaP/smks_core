from typing import List, Tuple, Union

from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.pymonk.core.limbs.settings._abstract_limb_settings import (
    _AbstractLimbSettings)
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class LimbSettings(_AbstractLimbSettings):
    """
    Provide default settings for every limb type.
    """
    def __init__(self):
        super().__init__()

        self.offset = (0, 0, 0)

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'GuideBuilder'), ]

    @property
    def conditional_post_guide_builders(self) -> list:
        return [(True, 'PostGuideBuilder'), ]

    @property
    def conditional_mod_builders(self) -> list:
        return []

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'RibbonRigBuilder'),
            (LimbAttribute.GEOMETRIES_VISIBILITY_SWITCH,
             'GeometriesVisibilitySwitchRigBuilder'),
            (True, 'PostRigBuilder'),
        ]

    @property
    def conditional_post_rig_builders(self) -> list:
        return []

    def get_conditional_builders(self, category: Category) -> List[
        Tuple[Union[CustomAttribute, bool],str]]:
        if category is Category.GUIDE:
            return self.conditional_guide_builders
        elif category is Category.POST_GUIDE:
            return self.conditional_post_guide_builders
        elif category is Category.MOD:
            return self.conditional_mod_builders
        elif category is Category.RIG:
            return self.conditional_rig_builders
        elif category is Category.POST_RIG:
            return self.conditional_post_rig_builders
        else:
            raise RuntimeError(f'Unrecognized category: {category}')
