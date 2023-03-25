from abc import abstractmethod

from smks_core.rigging.pymonk.maya_limb.builders.mod_builders\
    .abstract_mod_builder import \
    AbstractModBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class BaseModBuilder(AbstractModBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(BaseModBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        pass

    def delete(self):
        pass
