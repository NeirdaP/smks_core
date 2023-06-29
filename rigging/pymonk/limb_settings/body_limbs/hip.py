from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_rig_builder \
    import FkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.leg_ik_rig_builder\
    import LegIkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.\
    ribbon_rig_builder import RibbonRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .space_switch_rig_builder import SpaceSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class Hip(BaseSideLimb):
    def __init__(self):
        super(Hip, self).__init__()
        self.graph_offset = [2.5, 0]
        self.segments = 1
        self.auto_follow = True
        self.offset = (1, 0, 0)
        self.direction = (1, 0, 0)
        self.up_direction = (0, 1, 0)
        self.length = 2
        self.add_ik = False
        self.fk_orient_switch = False
        self.add_ribbon = True
        self.ribbon_sections = 5
