from smks_core.pymonk.assets.maya.builders.limb_initializers._abstract_limb_initializer import \
    _AbstractLimbInitializer
from smks_core.pymonk.assets.maya.limbs.model.attribute_types import \
    (SeparatorAttr, DoubleAttr, )


class EyeEyeballLimbInit(_AbstractLimbInitializer):
    _name = 'eyeball'

    def __init__(self, model, limb_settings):
        super().__init__(model, limb_settings)
        self.default_eyeball_ratio = limb_settings.default_eyeball_ratio

    def create_control_attributes(self):
        """
        Create Eyeball control attributes on PymelLimb
        """
        self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        default_eyeball_ratio_model_attr = DoubleAttr(
            f'{self._name}_ratio', min_value=0.01, max_value=1.0,
            dv=self.default_eyeball_ratio)
        self.add_attribute(default_eyeball_ratio_model_attr)
