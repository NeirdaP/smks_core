import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.base_builder import BaseBuilder
from smks_core.rigging.pymonk.maya_limb.builders.base_mod_builder import \
    BaseModBuilder

from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class RootModBuilder(BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootModBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_groups(self):
        self.global_msh_grp = self._create_global_group('msh')

    def _parent_groups(self):
        pass

    def create(self):
        LOGGER.info(f'Creating Mod for {self.pymel_limb}...')
        # create the whole mod elements of this limb
        self._create_groups()
        self._parent_groups()
