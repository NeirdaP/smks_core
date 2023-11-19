import pymel.core as pm

from smks_core.rigging.pymonk.builders.mod_builders._base_mod_builder import (
    _BaseModBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)


class RootModBuilder(_BaseModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)
        self._DELETE_ATTRIBUTES.update({Ae.GLOBAL_MOD_GRPS, Ae.MSH_GRP})

    def _parent_root_limb(self):
        root_model = self.root.model
        lock = pm.lockNode(root_model, q=True, lock=True)
        if lock:
            pm.lockNode(root_model, lock=False)
        root_model.setParent(self.global_system_grp)
        if lock:
            pm.lockNode(root_model, lock=True)

    def build(self):
        self._init_global_mod_groups()
        self._parent_root_limb()
