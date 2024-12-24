from smks_core.maya.nodes.attributes.attribute_types import (SeparatorAttr,
                                                             DoubleAttr)
from smks_core.pymonk.limbs.settings.body_limbs import Eye
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class EyeSpecularLimbInit(LimbInitializer):
    _name = 'specular'

    def __init__(self, limb, limb_settings: Eye):
        super().__init__(limb, limb_settings)
        self.default_specular_radius = limb_settings.default_specular_radius
        self.default_specular_depth_ratio = (
            limb_settings.default_specular_depth_ratio)
        self.default_specular_voffset = (
            limb_settings.default_specular_voffset)
        self.default_specular_hoffset = (
            limb_settings.default_specular_hoffset)

    def create_control_attributes(self):
        # create control attribute
        self.limb.attribute.add(SeparatorAttr(f'{self._name}_controls'))
        settings = (
            ('radius', self.default_specular_radius, (0.001, 10)),
            ('depth_ratio', self.default_specular_depth_ratio, (-10, 10)),
            ('vertical_offset', self.default_specular_voffset, (-10, 10)),
            ('horizontal_offset', self.default_specular_hoffset, (-10, 10)),
        )
        attributes = []
        for label, default_value, (min_value, max_value) in settings:
            model_attr = DoubleAttr(f'{self._name}_{label}',
                                    dv=default_value,
                                    min_value=min_value,
                                    max_value=max_value)
            attributes.append(self.limb.attribute.add(model_attr))
