from abc import abstractmethod

from smks_core.rigging.pymonk.builders.abstract_builder import \
    AbstractBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import \
    AttributesEnum


class AbstractModBuilder(AbstractBuilder):
    _DELETE_ATTRIBUTES = (AttributesEnum.SYSTEM_NODES, )

    def __init__(self, pymel_limb, limb_settings):
        super(AbstractModBuilder, self).__init__(pymel_limb, limb_settings)

    @abstractmethod
    def build(self):
        pass
