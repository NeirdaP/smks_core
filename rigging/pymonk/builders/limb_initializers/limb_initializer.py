from smks_core.rigging.pymonk.builders.limb_initializers.base_limb_initializer import BaseLimbInitializer


class LimbInitializer(BaseLimbInitializer):
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)
