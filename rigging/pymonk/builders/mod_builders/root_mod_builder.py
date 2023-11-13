import pymel.core as pm

from smks_core.rigging.pymonk.builders.mod_builders._base_mod_builder import (
    _BaseModBuilder)


class RootModBuilder(_BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)

    def _parent_root_limb(self):
        root_model = self.root.model
        lock = pm.lockNode(root_model, q=True, lock=True)
        if lock:
            pm.lockNode(root_model, lock=False)
        root_model.setParent(self.global_system_grp)
        if lock:
            pm.lockNode(root_model, lock=True)

    def build(self):
        self._init_global_groups()
        self._parent_root_limb()
