from abc import abstractmethod

from smks_core.rigging.pymonk.maya_limb.builders.abstract.abstract_builder import \
    AbstractBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class BaseModBuilder(AbstractBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(BaseModBuilder, self).__init__(pymel_limb, limb_settings)

    global_msh_grp = item_root_limb_property('msh_grp', None)

    @abstractmethod
    def build(self):
        pass

    @abstractmethod
    def delete(self):
        pass
