from smks_core.logging import LOGGER

from smks_core.pymonk.assets.maya.limbs.settings.center_limb_settings import \
    CenterLimbSettings
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


class Root(CenterLimbSettings):
    def __init__(self):
        super().__init__()
        self.graph_offset = (0, 0)
        self.graph_direction = (0, -1)
        self.secondary_graph_direction = [1, 0]
        self.offset = (0, 0, 0)
        # self.color = 'green'
        self.length = 1
        self.segments = 3
        self.auto_follow = False
        self.global_index = 0

        self._conditional_guide_builders = [(True, 'RootGuideBuilder'), ]
        self._conditional_mod_builders = [(True, 'RootModBuilder'), ]
        self._conditional_rig_builders = [(True, 'PreRigBuilder'),
                                          (True, 'RootRigBuilder'),
                                          (True, 'PostRigBuilder')]
        LOGGER.info(f'self.build_type: {self.get_build_type()}')
        LOGGER.info(f'self.limb_label: {self.get_limb_label()}')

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
    def color(self):
        return PymonkEnum.GREEN

    def get_initializer(self):
        LOGGER.debug(f'self.side: {self.side}')
        from smks_core.pymonk.assets.maya.builders.limb_initializers.root_limb_initializer import RootLimbInitializer
        return RootLimbInitializer
