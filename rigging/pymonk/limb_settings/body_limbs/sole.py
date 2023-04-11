from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_rig_builder \
    import \
    FkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .hand_rig_builder import \
    HandIkRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .post_rig_builder import \
    PostRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import \
    PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .skin_rig_builder import \
    SkinRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .sole_rig_builder import \
    SoleRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .space_switch_rig_builder import \
    SpaceSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class Sole(BaseSideLimb):
    def __init__(self):
        super(Sole, self).__init__()
        self.graph_offset = [0, 40]
        self.offset = (0, 0, 0)
        self.segments = 3
        self.length = 7.14
        self.direction = (0, 0, -1)
        self.up_direction = (1, 0, 0)
        self.width = self.length * .66
        self.add_ik = True

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            # (AttributesEnum.ADD_FK, FkRigBuilder),
            # (AttributesEnum.ADD_IK, HandIkRigBuilder),
            (AttributesEnum.ADD_IK, SoleRigBuilder),
            # (None, SkinRigBuilder),
            (AttributesEnum.SPACE_SWITCH, SpaceSwitchRigBuilder),
            # (AttributesEnum.RIBBON, RibbonRigBuilder)
            (None, PostRigBuilder),
        )

    # def get_rig_builders(self, pymel_limb):
    #     """
    #
    #     :param pymel_limb:
    #     :type pymel_limb:
    #     :return:
    #     :rtype: tuple
    #     """
    #     return SoleRigBuilder(pymel_limb, self),
