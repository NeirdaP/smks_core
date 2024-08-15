from smks_core.pymonk.assets.maya.builders.abstract_builder import AbstractBuilder
from smks_core.pymonk.assets.maya.limbs.model.attributes import (
    AttributesEnum)


class _AbstractModBuilder(AbstractBuilder):
    _DELETE_ATTRIBUTES = {AttributesEnum.SYSTEM_NODES, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
