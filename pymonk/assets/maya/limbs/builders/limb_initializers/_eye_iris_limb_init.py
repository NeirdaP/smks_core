from smks_core.maya.nodes.attributes.attribute_types import (SeparatorAttr,
                                                             DoubleAttr)
from smks_core.pymonk.assets.maya.limbs.builders.limb_initializers._abstract_limb_initializer import _AbstractLimbInitializer


class EyeIrisLimbInit(_AbstractLimbInitializer):
    _name = 'iris'

    def __init__(self, model, limb_settings):
        super().__init__(model, limb_settings)
        self.default_iris_radius = limb_settings.default_iris_radius
        self.default_iris_fade = limb_settings.default_iris_fade
        self.default_iris_radius_offset = (
            limb_settings.default_iris_radius_offset)
        self.default_iris_inner_depth = (
            limb_settings.default_iris_inner_depth)
        self.default_iris_outer_depth = (
            limb_settings.default_iris_outer_depth)
        self.default_iris_width = limb_settings.default_iris_width
        self.default_iris_height = limb_settings.default_iris_height

    def create_control_attributes(self):
        """
        Create PymelLimb attributes to control the iris settings
        """
        # create control attribute
        self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        settings = (
            ('radius', self.default_iris_radius, (0, 10)),
            ('fade', self.default_iris_fade, (0, 10)),
            ('radius_offset', self.default_iris_radius_offset, (0, 10)),
            ('inner_depth', self.default_iris_inner_depth, (-10, 10)),
            ('outer_depth', self.default_iris_outer_depth, (-10, 10)),
            ('width', self.default_iris_width, (0, 10)),
            ('height', self.default_iris_height, (0, 10)),
        )
        for label, default_value, (min_value, max_value) in settings:
            model_attr = DoubleAttr(f'{self._name}_{label}',
                                    min_value=min_value, max_value=max_value,
                                    dv=default_value)
            self.add_attribute(model_attr)