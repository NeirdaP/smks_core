from smks_core.rigging.pymonk.limb_settings.base_limbs.abstract_limb import \
    AbstractLimb
from smks_core.rigging.pymonk.maya_limb.builders.limb_initializers\
    .limb_initializer import LimbInitializer
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.guide_builder\
    import GuideBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.rig_builder \
    import RigBuilder


class BaseLimb(AbstractLimb):
    """
    Provide default settings base on each limb type
    """

    def __init__(self):
        super(BaseLimb, self).__init__()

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

    def get_rig_builders(self, pymel_limb):
        """
        Return a tuple of necessary RigBuilders
        :param pymel_limb:
        :type pymel_limb:
        :return: tuple of rig builder(s)
        :rtype: tuple
        """
        return RigBuilder(pymel_limb, self),
