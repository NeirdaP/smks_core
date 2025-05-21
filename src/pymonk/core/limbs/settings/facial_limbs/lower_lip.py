from smks_core.src.pymonk.core.limbs.settings.three_sides_limb_settings import(
    ThreeSidesLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class _LowerLip_DEBUG(ThreeSidesLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, 2]
        self.shape_preset = 'Sphere'
        self.shape_direction = (0, 0, 1)
        self.segments = 3
        self.add_ribbon = True
        self.sections = 5

    # @property
    # def conditional_guide_builders(self) -> list:
    #     return [(True, 'SimpleGuideBuilder'),]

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
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'LipRibbonRigBuilder'),
            (True, 'PostRigBuilder'), ]

    # @property
    # def conditional_post_rig_builders(self) -> list:
    #     return []
