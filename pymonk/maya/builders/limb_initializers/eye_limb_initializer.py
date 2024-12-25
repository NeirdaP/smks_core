from smks_core.maya.nodes.attributes.attribute_types import (SeparatorAttr,
                                                             DoubleAttr)
from smks_core.maya.nodes.create.dag import create_axes_locator_shape
from smks_core.pymonk.limbs.settings.body_limbs import Eye

from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class EyeLimbInitializer(LimbInitializer):

    def __init__(self, limb, limb_settings: Eye):
        super().__init__(limb, limb_settings)
        self._settings = limb_settings

        self._set_eye_shape()
        self._set_definition(limb_settings.definition)

        # Core
        self.limb.attribute.add(SeparatorAttr('eye_controls'))
        eye_radius_model_attribute = LimbAttribute.EYE_RADIUS
        eye_radius_model_attribute.dv = self.limb.radius
        eye_radius_attr = self.limb.attribute.add(eye_radius_model_attribute)
        self._check_eye_radius_attr(eye_radius_attr)
        self.connect_attr(LimbAttribute.RADIUS, LimbAttribute.EYE_RADIUS)
        self.limb.attribute.add(LimbAttribute.LOC_SIZE)

        # Eyeball
        self.default_eyeball_ratio = limb_settings.default_eyeball_ratio
        name = 'eyeball'
        self.limb.attribute.add(SeparatorAttr(f'{name}_controls'))
        default_eyeball_ratio_model_attr = DoubleAttr(f'{name}_ratio',
                min_value=0.01, max_value=1.0, dv=self.default_eyeball_ratio)
        self.limb.attribute.add(default_eyeball_ratio_model_attr)

        # Iris
        name = 'iris'
        self.default_iris_radius = limb_settings.default_iris_radius
        self.default_iris_fade = limb_settings.default_iris_fade
        self.default_iris_radius_offset = (
            limb_settings.default_iris_radius_offset)
        self.default_iris_inner_depth = limb_settings.default_iris_inner_depth
        self.default_iris_outer_depth = limb_settings.default_iris_outer_depth
        self.default_iris_width = limb_settings.default_iris_width
        self.default_iris_height = limb_settings.default_iris_height
        self.limb.attribute.add(SeparatorAttr(f'{name}_controls'))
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
            model_attr = DoubleAttr(f'{name}_{label}',
                                    min_value=min_value, max_value=max_value,
                                    dv=default_value)
            self.limb.attribute.add(model_attr)

        # Pupil
        name = 'pupil'
        settings = self.settings
        self.limb.attribute.add(SeparatorAttr(f'{name}_controls'))
        shared_kwargs = {'min_value': 0.0, 'max_value': 10.0}
        settings = (('radius', settings.default_pupil_radius),
                    ('depth', settings.default_pupil_depth),
                    ('width', settings.default_pupil_width),
                    ('height', settings.default_pupil_height))
        for label, default_value in settings:
            # self.pymel_limb.add_attr('double', f'{self._name}_{label}',
            #                          dv=default_value, **shared_kwargs)
            model_attr = DoubleAttr(f'{name}_{label}', dv=default_value,
                                    **shared_kwargs)
            self.limb.attribute.add(model_attr)

        # Specular
        self.default_specular_radius = limb_settings.default_specular_radius
        self.default_specular_depth_ratio = (
            limb_settings.default_specular_depth_ratio)
        self.default_specular_voffset = limb_settings.default_specular_voffset
        self.default_specular_hoffset = limb_settings.default_specular_hoffset
        name = 'specular'
        self.limb.attribute.add(SeparatorAttr(f'{name}_controls'))
        settings = (
            ('radius', self.default_specular_radius, (0.001, 10)),
            ('depth_ratio', self.default_specular_depth_ratio, (-10, 10)),
            ('vertical_offset', self.default_specular_voffset, (-10, 10)),
            ('horizontal_offset', self.default_specular_hoffset, (-10, 10)),
        )
        attributes = []
        for label, default_value, (min_value, max_value) in settings:
            model_attr = DoubleAttr(f'{name}_{label}', dv=default_value,
                                    min_value=min_value, max_value=max_value)
            attributes.append(self.limb.attribute.add(model_attr))

    @property
    def settings(self) -> Eye:
        return self._settings

    def _check_eye_radius_attr(self, eye_radius_attr):
        """
        TODO - Remove later
        Args:
            eye_radius_attr:

        Returns:

        """
        _eye_radius_attr = self.limb.attribute.get(
                LimbAttribute.EYE_RADIUS)
        if eye_radius_attr != _eye_radius_attr:
            raise AttributeError(
                f'Expected {eye_radius_attr} as self.pymel_limbs.eye_radius, '
                f'got {self.limb.attribute.eye_radius}')

    def _set_eye_shape(self):
        create_axes_locator_shape(self.limb.model)

    def _set_definition(self, definition):
        definition_attribute_model = LimbAttribute.DEFINITION
        definition_attribute_model.dv = definition

        new_attr = self.limb.attribute.add(definition_attribute_model)
        assert new_attr, f'Expected a new_attr, got: {new_attr}.'
        # value = self.get_attribute_value(LimbAttribute.DEFINITION)

        value = self.limb.definition
        assert value == definition, (f'Expected that the new_attr\'s'
                                     f'value be: {definition}, 'f'got: '
                                     f'{value}.')
