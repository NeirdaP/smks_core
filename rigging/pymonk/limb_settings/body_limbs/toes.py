from smks_core.rigging.pymonk.limb_settings.body_limbs.fingers import Fingers
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder\
    import PostRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.skin_rig_builder\
    import SkinRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .toes_rig_builder import \
    ToesRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import\
    AttributesEnum


class Toes(Fingers):
    def __init__(self):
        super(Toes, self).__init__()
        self.graph_offset = [0, 40]
        # self.offset = (0, 0, 0)
        # self.up_direction = (0, 1, 0)
        self.direction = (0, -.5, 1)
        self.segments = 1
        self.length = 3
        self.width = self.length * 4
        self.add_ik = True

        # amount of toes required
        self.amount = 1

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, ToesRigBuilder),
            (None, SkinRigBuilder),
            # (AttributesEnum.ORIENT_SWITCH, OrientSwitchRigBuilder),
            # (AttributesEnum.RIBBON, RibbonRigBuilder)
            (None, PostRigBuilder),
        )
