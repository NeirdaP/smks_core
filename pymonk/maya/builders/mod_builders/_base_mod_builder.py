from smks_core.pymonk.maya.builders.mod_builders.mod_builder import (
    ModBuilder)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class _BaseModBuilder(ModBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.allowed_elements.add(LimbAttribute.GLOBAL_MOD_GRPS)
