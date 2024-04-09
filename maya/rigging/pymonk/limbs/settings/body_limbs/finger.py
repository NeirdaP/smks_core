from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import \
    AttributesEnum
from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings


class Finger(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [3, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
        self.spread_factor = 1
        self.cup_factor = 0
        self.curl_min = 0
        self.curl_max = 90
        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributesEnum.ADD_FK, 'FingerFkRigBuilder'),
            (AttributesEnum.ADD_IK, 'FingerIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (AttributesEnum.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
