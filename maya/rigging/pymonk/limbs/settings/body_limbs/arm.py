from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum)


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

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (AttributesEnum.ADD_FK, 'FkRigBuilder'),
            (AttributesEnum.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributesEnum.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            # (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (AttributesEnum.ADD_RIBBON, 'ArmIkSplineRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            (AttributesEnum.IK_PARENT_SWITCH, 'ArmIkParentSwitchPostRigBuilder'),
        ]