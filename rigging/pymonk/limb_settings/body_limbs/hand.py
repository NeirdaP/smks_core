from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_orient_switch_rig_builder import \
    FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_rig_builder \
    import FkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.hand_ik_rig_builder \
    import HandIkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .hand_ik_parent_switch_rig_builder import HandIkParentSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class Hand(BaseSideLimb):
    def __init__(self):
        super(Hand, self).__init__()
        self.graph_offset = [0, 70]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 1
        self.add_ik = True
        self.ik_parent_switch = True

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, HandIkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, HandIkParentSwitchRigBuilder),
            (None, PostRigBuilder),
        )
