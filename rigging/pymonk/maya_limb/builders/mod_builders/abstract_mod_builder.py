from abc import abstractmethod

from smks_core.rigging.pymonk.maya_limb.builders.abstract_builder import \
    AbstractBuilder
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .abstract_guide_builder import AbstractGuideBuilder


class AbstractModBuilder(AbstractBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(AbstractModBuilder, self).__init__(pymel_limb, limb_settings)

    @abstractmethod
    def build(self):
        pass

    @abstractmethod
    def delete(self):
        pass
