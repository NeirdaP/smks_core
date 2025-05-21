from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)



class Hip(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2.5, 0]
        self.segments = 1
        self.auto_follow = True
        self.offset = (1, 0, 0)
        self.direction = (1, 0, 0)
        self.up_direction = (0, 1, 0)
        self.length = 2
        self.add_ik = True
        self.fk_orient_switch = False
        self.add_ribbon = False
        self.sections = 5

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'SingleIkRigBuilder'),  # Hip Specific
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
