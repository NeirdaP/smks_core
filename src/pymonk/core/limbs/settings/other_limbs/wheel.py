from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.limbs.settings.other_limbs.custom_limb import Custom


class Wheel(Custom):

    def __init__(self, limb_label):
        super().__init__(limb_label)

        self.segments = 1
        self.graph_offset = [self.segments, 0]
        self.offset = (0, 0, 0)
        self.length = 5
        self.add_ik = False
        self.fk_orient_switch = True
        self.ik_parent_switch = False
        self.add_ribbon = False
        self.sections = 5
        self.add_mid_anims = True

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (LimbAttribute.ADD_FK, 'FkRigBuilder'),
            # (AttributesEnum.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (LimbAttribute.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            # (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'ArmIkSplineRigBuilder'),
            (True, 'WheelRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            # (AttributesEnum.IK_PARENT_SWITCH, 'ArmIkParentSwitchPostRigBuilder'),
        ]
