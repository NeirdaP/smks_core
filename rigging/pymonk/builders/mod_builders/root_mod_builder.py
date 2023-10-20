import pymel.core as pm

from smks_core.rigging.pymonk.builders.mod_builders.base_mod_builder \
    import BaseModBuilder


class RootModBuilder(BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootModBuilder, self).__init__(pymel_limb, limb_settings)

    def _parent_root_limb(self):
        lock = pm.lockNode(self.root, q=True, lock=True)
        if lock:
            pm.lockNode(self.root, lock=False)
        self.root.setParent(self.global_system_grp)
        if lock:
            pm.lockNode(self.root, lock=True)

    def build(self):
        self._init_global_groups()
        self._parent_root_limb()
