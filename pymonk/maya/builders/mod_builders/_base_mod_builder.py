from smks_core.pymonk.maya.builders.mod_builders._abstract_mod_builder import (
    _AbstractModBuilder)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry


class _BaseModBuilder(_AbstractModBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb.connections.delete_attributes.add(
                AttributeRegistry.GLOBAL_MOD_GRPS)
