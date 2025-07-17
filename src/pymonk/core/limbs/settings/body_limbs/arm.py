from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class Arm(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.segments = 2
        self.graph_offset = [self.segments, 0]
        self.offset = (0, 0, 0)
        self.length = 30
        self.add_ik = True
        self.fk_orient_switch = True
        self.ik_parent_switch = True
        self.add_ribbon = True
        self.sections = 5
        self.add_mid_anims = True

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'ArmGuideBuilder'), ]

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.ADD_IK, 'HingeIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            # (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'ArmIkSplineRigBuilder'),
            (True, 'PostRigBuilder'),
        ]

    @property
    def conditional_post_rig_builders(self) -> list:
        return [
            (LimbAttribute.IK_PARENT_SWITCH,
             'ArmIkParentSwitchPostRigBuilder'),
        ]
