from smks_core.logging import LOGGER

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
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class Hand(BaseSideLimb):
    def __init__(self):
        super(Hand, self).__init__()
        self.graph_offset = [70, 0]
        self.offset = (0, 0, 0)
        self.segments = 1
        self.length = 5
        self.ik = True

    def get_rig_builders(self, pymel_limb) -> list:
        """
        Return a tuple of necessary RigBuilders
        :param pymel_limb: PymelLimb
        :type pymel_limb: PymelLimb
        :return: list of rig builder(s)
        :rtype: list
        """
        LOGGER.debug(f'Getting rig_builders from pymel_limb {pymel_limb}...')

        rig_builders = []
        conditional_builders = (
            (None, PreRigBuilder),
            (AttributesEnum.FK, FkRigBuilder),
            (AttributesEnum.IK, HandIkRigBuilder),
            (None, SkinRigBuilder),
            # (AttributesEnum.ORIENT_SWITCH, OrientSwitchRigBuilder),
            # (AttributesEnum.RIBBON, RibbonRigBuilder)
            (None, PostRigBuilder),
        )
        for attr_name, builder_type in conditional_builders:
            if attr_name is None or pymel_limb.get_attribute(attr_name).get():
                LOGGER.debug(f'Adding {builder_type} {pymel_limb}...')
                rig_builders.append(builder_type(pymel_limb, self))
        LOGGER.debug(f'pymel_limb {pymel_limb} has {len(rig_builders)} '
                     f'builders...')
        return rig_builders
