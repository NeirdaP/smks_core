from smks_core.rigging.pymonk.builders.limb_initializers.\
    _abstract_limb_initializer import _AbstractLimbInitializer


class LimbInitializer(_AbstractLimbInitializer):
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)
