from smks_core.pymonk.assets.maya.limbs.builders.abstract_builder import AbstractBuilder
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)


class _AbstractModBuilder(AbstractBuilder):
    _DELETE_ATTRIBUTES = {AttributeRegistry.SYSTEM_NODES, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
