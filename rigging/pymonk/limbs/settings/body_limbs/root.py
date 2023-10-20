from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.settings.center_limb_settings import \
    CenterLimbSettings
from smks_core.rigging.pymonk.builders.guide_builders.root_guide_builder import RootGuideBuilder
from smks_core.rigging.pymonk.builders.limb_initializers.root_limb_initializer import \
    RootLimbInitializer

from smks_core.rigging.pymonk.builders.mod_builders.root_mod_builder \
    import RootModBuilder
from smks_core.rigging.pymonk.builders.rig_builders.post_rig_builder \
    import PostRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.pre_rig_builder \
    import PreRigBuilder

from smks_core.rigging.pymonk.builders.rig_builders.root_rig_builder \
    import RootRigBuilder
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class Root(CenterLimbSettings):
    def __init__(self):
        super(Root, self).__init__()
        self.graph_offset = (0, 0)
        self.graph_direction = (0, 1)
        self.offset = (0, 0, 0)
        # self.color = 'green'
        self.length = 1
        self.segments = 3
        self.auto_follow = False
        self.global_index = 0

    @property
    def asset_name(self):
        return self._asset_name

    @asset_name.setter
    def asset_name(self, asset_name):
        assert isinstance(asset_name, str), ('Expected an asset_name of type '
                                             f'str, got: {asset_name} of '
                                             f'type: {type(asset_name)}.')
        self._asset_name = asset_name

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

    def initialize(self, pymel_limb):
        LOGGER.debug(f'self.side: {self.side}')
        RootLimbInitializer(pymel_limb, self)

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
