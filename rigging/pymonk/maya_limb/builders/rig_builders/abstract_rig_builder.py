from smks_core.rigging.pymonk.maya_limb.builders.mod_builders\
    .abstract_mod_builder import AbstractModBuilder


class AbstractRigBuilder(AbstractModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(AbstractRigBuilder, self).__init__(pymel_limb, limb_settings)
