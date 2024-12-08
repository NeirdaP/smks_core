from smks_core.pymonk.maya.builders.abstract_builder import AbstractBuilder
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class _AbstractModBuilder(AbstractBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb.deletable_attributes = {LimbAttribute.SYSTEM_NODES, }
