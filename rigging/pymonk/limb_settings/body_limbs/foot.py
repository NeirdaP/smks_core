from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_orient_switch_rig_builder import \
    FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .foot_ik_parent_space_switch_rig_builder import FootIkParentSpaceSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.foot_ik_rig_builder \
    import FootIkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.skin_rig_builder\
    import SkinRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder\
    import PostRigBuilder

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class Foot(BaseSideLimb):
    def __init__(self):
        super(Foot, self).__init__()
        self.graph_offset = [0, 70]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 4
        self.direction = (0, -.5, 1)
        self.up_direction = (0, 1, 0)
        self.width = self.length * .66
        self.add_ik = True
        self.ik_parent_switch = True

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, FootIkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH,
             FootIkParentSpaceSwitchRigBuilder),
            # (AttributesEnum.RIBBON, RibbonRigBuilder)
            (None, PostRigBuilder),
        )
