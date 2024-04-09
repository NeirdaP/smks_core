from smks_core.maya.rigging.pymonk.builders.abstract_builder import AbstractBuilder
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import \
    AttributesEnum


class _AbstractModBuilder(AbstractBuilder):
    _DELETE_ATTRIBUTES = {AttributesEnum.SYSTEM_NODES, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
