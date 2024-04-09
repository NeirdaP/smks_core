from smks_core.maya.rigging.pymonk.builders.mod_builders._abstract_mod_builder import \
    _AbstractModBuilder
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)


class _BaseModBuilder(_AbstractModBuilder):
    _DELETE_ATTRIBUTES = {Ae.GLOBAL_MOD_GRPS, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
