from smks_core.rigging.pymonk.builders.rig_builders.ik_spline_rig_builder import \
    IkSplineRigBuilder
from smks_core.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings
from smks_core.rigging.pymonk.builders.rig_builders.fk_orient_switch_rig_builder import FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder \
    import FkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.leg_ik_rig_builder \
    import LegIkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.pre_rig_builder \
    import PreRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ribbon_rig_builder import RibbonRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum


class Leg(SideLimbSettings):
    def __init__(self):
        super(Leg, self).__init__()
        self.graph_offset = [0, 2]
        self.graph_direction = (0, 1)
        self.segments = 2
        self.offset = (0, -4, 0)
        self.direction = (0, -1, 0)
        self.up_direction = (0, 0, 1)
        self.length = 42.5
        self.add_ik = True
        self.fk_orient_switch = True
        self.ik_parent_switch = True
        self.add_ribbon = True
        self.sections = 10
        self.add_mid_anims = True

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, LegIkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            # (AttributesEnum.ADD_RIBBON, RibbonRigBuilder),
            (AttributesEnum.ADD_RIBBON, IkSplineRigBuilder),
            (None, PostRigBuilder),
        )
