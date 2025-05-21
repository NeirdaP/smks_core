from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class Hand(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2, 0]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 1
        self.add_ik = True
        self.ik_parent_switch = True

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'HandGuideBuilder'), ]

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.ADD_IK, 'HandIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (True, 'HandFingersRigBuilder'),
            (True, 'PostRigBuilder'),
        ]

    @property
    def conditional_post_rig_builders(self) -> list:
        return [
            (LimbAttribute.IK_PARENT_SWITCH,
             'HandIkParentSwitchPostRigBuilder'),
            (True, 'HandClavicleAimIkPostRigBuilder'),
        ]
