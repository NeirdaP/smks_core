from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limb_settings.base_limbs.abstract_limb import \
    AbstractLimb
from smks_core.rigging.pymonk.maya_limb.builders.limb_initializers\
    .limb_initializer import LimbInitializer
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.guide_builder\
    import GuideBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_orient_switch_rig_builder import \
    FkOrientSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.fk_parent_switch_rig_builder import \
    FkParentSwitchRigBuilder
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
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ribbon_rig_builder \
    import RibbonRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.skin_rig_builder \
    import SkinRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .space_switch_rig_builder import \
    SpaceSwitchRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class BaseLimb(AbstractLimb):
    """
    Provide default settings base on each limb type
    """

    def __init__(self):
        super(BaseLimb, self).__init__()

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (AttributesEnum.ADD_FK, FkRigBuilder),
            (AttributesEnum.ADD_IK, IkRigBuilder),
            (None, SkinRigBuilder),
            (AttributesEnum.FK_ORIENT_SWITCH, FkOrientSwitchRigBuilder),
            (AttributesEnum.FK_PARENT_SWITCH, FkParentSwitchRigBuilder),
            (AttributesEnum.IK_PARENT_SWITCH, IkParentSwitchRigBuilder),
            (AttributesEnum.RIBBON, RibbonRigBuilder),
            (None, PostRigBuilder),
        )

    def initialize(self, pymel_limb, global_index):
        LimbInitializer(pymel_limb, self, global_index)

    def get_guide_builder(self, pymel_limb):
        return GuideBuilder(pymel_limb, self)

    def get_mod_builders(self, pymel_limb):
        """
        Return a tuple of necessary ModBuilders (ModBuilders should be run
        prior to Rig Builders)
        :param pymel_limb:
        :type pymel_limb: PymelLimb
        :return: empty tuple
        :rtype: tuple()
        """
        return tuple()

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
        for attr_name, builder_type in self.conditional_rig_builders:
            if attr_name is None or pymel_limb.get_attribute(attr_name).get():
                LOGGER.debug(f'Adding {builder_type} {pymel_limb}...')
                rig_builders.append(builder_type(pymel_limb, self))
        LOGGER.debug(f'pymel_limb {pymel_limb} has {len(rig_builders)} '
                     f'builders...')
        return rig_builders
