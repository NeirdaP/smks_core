from smks_core.rigging.pymonk.builders.rig_builders.ik_spline_rig_builder import \
    IkSplineRigBuilder
from smks_core.rigging.pymonk.limbs.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb
from smks_core.rigging.pymonk.builders.rig_builders.fk_orient_switch_rig_builder import FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder \
    import FkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.pre_rig_builder \
    import PreRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ribbon_rig_builder \
    import RibbonRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum


class Arm(BaseSideLimb):
    def __init__(self):
        super(Arm, self).__init__()
        self.segments = 2
        self.graph_offset = [self.segments, 0]
        self.offset = (0, 0, 0)
        self.length = 30
        self.add_ik = True
        self.fk_orient_switch = True
        self.ik_parent_switch = True
        self.add_ribbon = True
        self.ribbon_sections = 10
        self.add_mid_anims = True

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, IkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            # (AttributesEnum.ADD_RIBBON, RibbonRigBuilder),
            (AttributesEnum.ADD_RIBBON, IkSplineRigBuilder),
            (None, PostRigBuilder),
        )