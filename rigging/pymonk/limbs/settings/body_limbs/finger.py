from smks_core.rigging.pymonk.builders.rig_builders.finger_ik_rig_builder import \
    FingerIkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_orient_switch_rig_builder import \
    FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_parent_switch_rig_builder import \
    FkParentSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import \
    FkRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.post_rig_builder import \
    PostRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.pre_rig_builder import \
    PreRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.ribbon_rig_builder import \
    RibbonRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.skin_rig_builder import \
    SkinRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings


class Finger(SideLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = [3, 0]
        self.offset = (0, 0, 0)
        self.up_direction = (0, 1, 0)
        self.segments = 3
        self.length = 10
        self._conditional_rig_builders = (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, FingerIkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.FK_PARENT_SWITCH, FkParentSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            (AttributesEnum.ADD_RIBBON, RibbonRigBuilder),
            (None, PostRigBuilder),
        )
