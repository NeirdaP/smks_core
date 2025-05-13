from smks_core.src.pymonk.core.limbs.settings.three_sides_limb_settings import (
    ThreeSidesLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class UpperLip(ThreeSidesLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -2]
        self.shape_preset = 'sphere'
        self.shape_direction = (0, 0, 1)
        self.segments = 3
        self.add_ribbon = True
        self.sections = 5
        self._conditional_guide_builders = [(True, 'SimpleGuideBuilder'),]

        self._conditional_rig_builders = [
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
