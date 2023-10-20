from smks_core.rigging.pymonk.builders.mod_builders.abstract_mod_builder import \
    AbstractModBuilder


class BaseModBuilder(AbstractModBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(BaseModBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        pass
