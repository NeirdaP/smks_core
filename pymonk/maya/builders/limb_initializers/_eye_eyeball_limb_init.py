from smks_core.maya.nodes.attributes.attribute_types import (SeparatorAttr,
                                                             DoubleAttr)
from smks_core.pymonk.limbs.settings.body_limbs import Eye
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class EyeEyeballLimbInit(LimbInitializer):
    _name = 'eyeball'

    def __init__(self, limb, limb_settings: Eye):
        super().__init__(limb, limb_settings)
        self.default_eyeball_ratio = limb_settings.default_eyeball_ratio

    def create_control_attributes(self):
        """
        Create Eyeball control attributes on PymelLimb
        """
        self.limb.attribute.add(SeparatorAttr(f'{self._name}_controls'))
        default_eyeball_ratio_model_attr = DoubleAttr(
                f'{self._name}_ratio', min_value=0.01, max_value=1.0,
                dv=self.default_eyeball_ratio)
        self.limb.attribute.add(default_eyeball_ratio_model_attr)
