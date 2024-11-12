from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)
from smks_core.pymonk.assets.maya.limbs.settings.other_limbs import Custom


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
            (AttributeRegistry.ADD_FK, 'FkRigBuilder'),
            # (AttributesEnum.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributeRegistry.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            # (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'ArmIkSplineRigBuilder'),
            (True, 'WheelRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            # (AttributesEnum.IK_PARENT_SWITCH, 'ArmIkParentSwitchPostRigBuilder'),
        ]
