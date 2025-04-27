from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute



class Metacarpals(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [2, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 1
        self.length = 3
        self.width = self.length
        self.spread_factor = 0
        self.cup_factor = 0
        self.curl_min = 0
        self.curl_max = 0
        # self.amount = 5
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'MetacarpalFkRigBuilder'),
            (LimbAttribute.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (LimbAttribute.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (LimbAttribute.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (LimbAttribute.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (LimbAttribute.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        # self._conditional_rig_builders = [
        #     (True, 'PreRigBuilder'),
        #     (AttributesEnum.ADD_FK, 'FingerFkRigBuilder'),
        #     (AttributesEnum.ADD_IK, 'FingerIkRigBuilder'),
        #     (True, 'SkinRigBuilder'),
        #     (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
        #     (AttributesEnum.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
        #     (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
        #     (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
        #     (True, 'PostRigBuilder'),
        # ]
