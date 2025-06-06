from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class Jaw(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [4, -12]
        self.shape_preset = 'HalfMoon'
        self.segments = 1
        self.shape_direction = (0, -1, 0)

    # @property
    # def conditional_guide_builders(self) -> list:
    #     return [(True, 'GuideBuilder'), ]

    # @property
    # def conditional_post_guide_builders(self) -> list:
    #     return [(True, 'PostGuideBuilder'), ]

    # @property
    # def conditional_mod_builders(self) -> list:
    #     return []

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            # (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.ADD_FK, 'JawFkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'),
            (True, 'JawSkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]

    @property
    def conditional_post_rig_builders(self) -> list:
        # return [(True, 'JawFkStretchPostRigBuilder'),]  # TODO - Implement
        # return [(True, 'FkStretchPostRigBuilder'),]
        return []
