from smks_core.pymonk.assets.maya.builders.limb_initializers.\
    _abstract_limb_initializer import _AbstractLimbInitializer


class LimbInitializer(_AbstractLimbInitializer):
    def __init__(self, model, limb_settings):
        super().__init__(model, limb_settings)
