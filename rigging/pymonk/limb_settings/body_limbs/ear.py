from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_orient_switch_rig_builder import \
    FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_rig_builder \
    import FkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .ribbon_rig_builder import RibbonRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .space_switch_rig_builder import SpaceSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class Ear(BaseSideLimb):
    def __init__(self):
        super(Ear, self).__init__()
        self.graph_offset = [2, 0]
        self.offset = (8, 0, 0)
        self.up_direction = (0, 0, -1)
        self.segments = 2
        self.length = 5
        self.add_ik = False
        self.fk_orient_switch = False
        self.add_ribbon = True
        self.ribbon_sections = 5

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, IkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            (AttributesEnum.ADD_RIBBON, RibbonRigBuilder),
            (None, PostRigBuilder),
        )
