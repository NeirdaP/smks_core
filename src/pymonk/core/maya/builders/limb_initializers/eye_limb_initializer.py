from smks_core.src.maya.nodes.attributes.attribute_types import SeparatorAttr
from smks_core.src.maya.nodes.create import create_axes_locator_shape
from smks_core.src.pymonk.core.limbs.settings.body_limbs import Eye
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes import EyeLimbAttribute

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class EyeLimbInitializer(LimbInitializer):

    def __init__(self, limb, limb_settings: Eye):
        super().__init__(limb, limb_settings)
        self._settings = limb_settings

        self._set_eye_shape()
        self._set_definition(limb_settings.definition)

        eye_radius_model_attribute = EyeLimbAttribute.EYE_RADIUS
        eye_radius_model_attribute.dv = self.limb.radius

        eye_attributes = [EyeLimbAttribute.CARTOON_STYLE,
                          EyeLimbAttribute.HERGE_STYLE,
                          SeparatorAttr('eye_controls'),
                           eye_radius_model_attribute,
                           EyeLimbAttribute.LOC_SIZE,
                           SeparatorAttr('eyeball_controls'),
                           EyeLimbAttribute.EYEBALL_RATIO,
                           SeparatorAttr('iris_controls'),
                           EyeLimbAttribute.IRIS_RADIUS,
                           EyeLimbAttribute.IRIS_FADE,
                           EyeLimbAttribute.IRIS_RADIUS_OFFSET,
                           EyeLimbAttribute.IRIS_INNER_DEPTH,
                           EyeLimbAttribute.IRIS_OUTER_DEPTH,
                           EyeLimbAttribute.IRIS_WIDTH,
                           EyeLimbAttribute.IRIS_HEIGHT,
                           SeparatorAttr('pupil_controls'),
                           EyeLimbAttribute.PUPIL_RADIUS,
                           EyeLimbAttribute.PUPIL_DEPTH,
                           EyeLimbAttribute.PUPIL_WIDTH,
                           EyeLimbAttribute.PUPIL_HEIGHT,
                           SeparatorAttr('specular_controls'),
                           EyeLimbAttribute.SPECULAR_RADIUS,
                           EyeLimbAttribute.SPECULAR_DEPTH_RATIO,
                           EyeLimbAttribute.SPECULAR_VERTICAL_OFFSET,
                           EyeLimbAttribute.SPECULAR_HORIZONTAL_OFFSET]
        for model_attr in eye_attributes:
            self.limb.attribute.add(model_attr)
        self.connect_attr(LimbAttribute.RADIUS, EyeLimbAttribute.EYE_RADIUS)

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
        _eye_radius_attr = self.limb.attribute.get(EyeLimbAttribute.EYE_RADIUS)
        if eye_radius_attr != _eye_radius_attr:
            raise AttributeError(
                f'Expected {eye_radius_attr} as self.pymel_limbs.eye_radius, '
                f'got {self.limb.attribute.eye_radius}')

    def _set_eye_shape(self):
        create_axes_locator_shape(self.limb.model)

    def _set_definition(self, definition):
        definition_attribute_model = EyeLimbAttribute.DEFINITION
        definition_attribute_model.dv = definition

        new_attr = self.limb.attribute.add(definition_attribute_model)
        assert new_attr, f'Expected a new_attr, got: {new_attr}.'
        # value = self.get_attribute_value(LimbAttribute.DEFINITION)

        value = self.limb.definition
        assert value == definition, (f'Expected that the new_attr\'s'
                                     f'value be: {definition}, 'f'got: '
                                     f'{value}.')
