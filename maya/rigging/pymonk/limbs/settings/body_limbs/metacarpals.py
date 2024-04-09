from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings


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
            (Ae.ADD_FK, 'MetacarpalFkRigBuilder'),
            (Ae.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (Ae.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (Ae.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (Ae.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (Ae.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (Ae.ADD_RIBBON, 'RibbonRigBuilder'),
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
