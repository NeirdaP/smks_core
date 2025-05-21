from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Spine(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -2]
        self.graph_direction = (0, 1)
        self.segments = 3
        self.length = 20
        self.add_ribbon = True
        self.sections = 5
        self.add_mid_anims = False
        self.auto_follow = True

        self.mass_comp_amount = 1

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'SpineFkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'),
            (True, 'SpineSkinRigBuilder'),  # Spine Specific
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (Ae.ADD_RIBBON, 'RibbonRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'SpineIkSplineRigBuilder'),  # Specific
            (True, 'PostRigBuilder'),
        ]
