import pymel.core as pm

from smks_core.pymonk.builders.limb_initializers._abstract_limb_initializer import \
    _AbstractLimbInitializer
from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import (
    SeparatorAttr)


class EyeCoreLimbInit(_AbstractLimbInitializer):
    def __init__(self, model, limb_settings):
        super().__init__(model, limb_settings)

    @property
    def eye_radius_attr(self):
        return self.get_attribute(Ae.EYE_RADIUS)

    @property
    def eye_radius(self):
        return self.get_attribute_value(Ae.EYE_RADIUS)

    def _check_eye_radius_attr(self, eye_radius_attr):
        """
        TODO - Remove later
        :param eye_radius_attr:
        :return:
        """
        if eye_radius_attr != self.eye_radius_attr:
            raise AttributeError(
                f'Expected {eye_radius_attr} as self.pymel_limbs.eye_radius, '
                f'got {self.eye_radius}')

    def create_control_attributes(self):
        """
                Create eye radius and locator size control attributes on eye_loc
                """
        self.add_attribute(SeparatorAttr('eye_controls'))
        eye_radius_model_attribute = Ae.EYE_RADIUS
        eye_radius_model_attribute.dv = self.radius
        eye_radius_attr = self.add_attribute(eye_radius_model_attribute)
        self._check_eye_radius_attr(eye_radius_attr)
        pm.connectAttr(self.radius_attr, self.eye_radius_attr)
        self.add_attribute(Ae.LOC_SIZE)
