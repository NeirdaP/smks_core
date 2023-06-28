from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb \
    import BaseSideLimb
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.\
    sole_guide_builder import SoleGuideBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.\
    fk_orient_switch_rig_builder import FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.\
    ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .sole_rig_builder import SoleRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum


class Sole(BaseSideLimb):
    def __init__(self):
        super(Sole, self).__init__()
        self.graph_offset = [0, 1.5]
        self.offset = (0, 0, 0)
        self.segments = 3
        self.length = 7.14
        self.direction = (0, 0, -1)
        self.up_direction = (1, 0, 0)
        self.width = self.length * .66
        self.add_ik = True

    def get_guide_builder(self, pymel_limb):
        return SoleGuideBuilder(pymel_limb, self)

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_IK, SoleRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            (None, PostRigBuilder),
        )
