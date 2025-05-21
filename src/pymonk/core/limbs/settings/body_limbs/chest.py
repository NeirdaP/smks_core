from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute as Ae)
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)


class Chest(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [0, -2]
        # self.offset = (0, 5, 0)
        self.segments = 1
        self.length = 5
        self.add_ribbon = False

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (Ae.ADD_FK, 'ChestRigBuilder'),
            # (Ae.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (Ae.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (Ae.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (Ae.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (Ae.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (Ae.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
