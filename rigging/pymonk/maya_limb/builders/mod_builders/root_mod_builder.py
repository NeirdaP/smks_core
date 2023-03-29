from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders.mod_builders.base_mod_builder \
    import BaseModBuilder


class RootModBuilder(BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootModBuilder, self).__init__(pymel_limb, limb_settings)

    def _parent_root_limb(self):
        self.root.setParent(self.global_system_grp)

    def build(self):
        self._init_global_groups()
        self._parent_root_limb()

    def delete(self):
        pass
