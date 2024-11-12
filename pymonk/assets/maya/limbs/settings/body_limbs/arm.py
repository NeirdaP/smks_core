from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)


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
            (AttributeRegistry.ADD_FK, 'FkRigBuilder'),
            (AttributeRegistry.ADD_IK, 'IkRigBuilder'),
            (True, 'SkinRigBuilder'),
            (AttributeRegistry.FK_ORIENT_SWITCH, 'FkOrientSwitchRigBuilder'),
            # (AttributesEnum.IK_PARENT_SWITCH, 'IkParentSwitchRigBuilder'),
            # (AttributesEnum.ADD_RIBBON, 'RibbonRigBuilder'),
            (AttributeRegistry.ADD_RIBBON, 'ArmIkSplineRigBuilder'),
            (True, 'PostRigBuilder'),
        ]
        self._conditional_post_rig_builders = [
            (AttributeRegistry.IK_PARENT_SWITCH, 'ArmIkParentSwitchPostRigBuilder'),
        ]