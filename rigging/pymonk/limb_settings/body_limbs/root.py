from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limb_settings.base_limbs.base_center_limb import \
    BaseCenterLimb
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .root_guide_builder import RootGuideBuilder
from smks_core.rigging.pymonk.maya_limb.builders.limb_initializers\
    .root_limb_initializer import RootLimbInitializer
from smks_core.rigging.pymonk.maya_limb.builders.mod_builders.root_mod_builder \
    import RootModBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder\
    import PostRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder

from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.root_rig_builder \
    import RootRigBuilder
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class Root(BaseCenterLimb):
    def __init__(self):
        super(Root, self).__init__()
        self.graph_offset = (0, 0)
        self.graph_direction = (0, 1)
        self.offset = (0, 0, 0)
        # self.color = 'green'
        self.length = 1
        self.segments = 3
        self.auto_follow = False

    @property
    def conditional_rig_builders(self):
        return (
            (None, PreRigBuilder),
            (None, RootRigBuilder),
            (None, PostRigBuilder),
        )

    @property
    def color(self):
        return PymonkEnum.GREEN

    def initialize(self, pymel_limb, asset_name):
        LOGGER.debug(f'self.side: {self.side}')
        RootLimbInitializer(pymel_limb, self, asset_name)

    def get_guide_builder(self, pymel_limb):
        return RootGuideBuilder(pymel_limb, self)

    def get_mod_builders(self, pymel_limb):
        """
        Return a tuple of necessary ModBuilders (ModBuilders should be run
        prior to Rig Builders)
        :param pymel_limb:
        :type pymel_limb: PymelLimb
        :return: tuple of mod builder(s)
        :rtype: tuple
        """
        return RootModBuilder(pymel_limb, self),
