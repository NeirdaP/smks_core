from abc import abstractmethod

from smks_core.rigging.pymonk.builders.abstract_builder import \
    AbstractBuilder


class AbstractModBuilder(AbstractBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(AbstractModBuilder, self).__init__(pymel_limb, limb_settings)

    @abstractmethod
    def build(self):
        pass

    @abstractmethod
    def delete(self):
        pass
