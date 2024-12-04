from smks_core.pymonk.maya.builders.abstract_builder import AbstractBuilder
from smks_core.pymonk.maya.attribute_registry import (
    AttributeRegistry)


class _AbstractModBuilder(AbstractBuilder):
    # _DELETE_ATTRIBUTES = {AttributeRegistry.SYSTEM_NODES, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb.deletable_attributes = {AttributeRegistry.SYSTEM_NODES, }
