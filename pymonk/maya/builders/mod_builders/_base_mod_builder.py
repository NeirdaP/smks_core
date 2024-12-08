from smks_core.pymonk.maya.builders.mod_builders._abstract_mod_builder import (
    _AbstractModBuilder)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class _BaseModBuilder(_AbstractModBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb.deletable_attributes.add(LimbAttribute.GLOBAL_MOD_GRPS)
