from smks_core.rigging.pymonk.maya_limb.builders.abstract_builder import \
    AbstractBuilder


class BaseModBuilder(AbstractBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(BaseModBuilder, self).__init__(pymel_limb, limb_settings)

    def build(self):
        pass

    def delete(self):
        pass
