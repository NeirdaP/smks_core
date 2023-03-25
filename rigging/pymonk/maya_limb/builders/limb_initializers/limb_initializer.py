from smks_core.rigging.pymonk.maya_limb.builders.limb_initializers\
    .base_limb_initializer import BaseLimbInitializer


class LimbInitializer(BaseLimbInitializer):
    def __init__(self, pymel_limb, limb_settings, global_index):
        super(LimbInitializer, self).__init__(pymel_limb, limb_settings,
                                              global_index)
