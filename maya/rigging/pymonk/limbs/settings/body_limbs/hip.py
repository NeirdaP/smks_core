from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings import (
    SideLimbSettings)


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
        self.add_ik = False
        self.fk_orient_switch = False
        self.add_ribbon = False
        self.sections = 5

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (Ae.ADD_FK, 'FkRigBuilder'),
            (Ae.IS_FK_CHAIN, 'FkChainRigBuilder'),
            (Ae.ADD_IK, 'SingleIkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (Ae.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            (Ae.FK_PARENT_SWITCH, 'FkParentSwitchRigBuilder'),
            (Ae.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            (Ae.ADD_RIBBON, 'RibbonRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = []
