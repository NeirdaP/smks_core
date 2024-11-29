from smks_core.pymonk.assets.maya.limbs.builders.mod_builders._abstract_mod_builder import \
    _AbstractModBuilder
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class _BaseModBuilder(_AbstractModBuilder):
    _DELETE_ATTRIBUTES = {Ae.GLOBAL_MOD_GRPS, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
