from smks_core.src.maya.enums import MayaColorName
from smks_core.src.pymonk.core.limbs.settings.center_limb_settings import (
    CenterLimbSettings)
from smks_core.src.python.object_types import check_type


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

    @property
    def asset_name(self):
        return self._asset_name

    @asset_name.setter
    def asset_name(self, asset_name: str):
        check_type(asset_name, str, 'asset_name')
        self._asset_name = asset_name

    @property
    def color(self):
        return MayaColorName.GREEN.value

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'RootGuideBuilder'), ]

    @property
    def conditional_mod_builders(self) -> list:
        return [(True, 'RootModBuilder'), ]

    @property
    def conditional_rig_builders(self) -> list:
        return [(True, 'PreRigBuilder'),
                (True, 'RootRigBuilder'),
                (True, 'PostRigBuilder')]
