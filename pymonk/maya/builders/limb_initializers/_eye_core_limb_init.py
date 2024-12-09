from smks_core.maya.nodes.attributes.attribute_types import SeparatorAttr
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class EyeCoreLimbInit(LimbInitializer):

    # @property
    # def eye_radius(self):
    #  DEPRECATED - use limb.attribute.get_value instead
    #     return self.limb.attribute.get_value(Ar.EYE_RADIUS)

    def _check_eye_radius_attr(self, eye_radius_attr):
        """
        TODO - Remove later
        :param eye_radius_attr:
        :return:
        """
        _eye_radius_attr = self.limb.attribute.get(
                LimbAttribute.EYE_RADIUS)
        if eye_radius_attr != _eye_radius_attr:
            raise AttributeError(
                f'Expected {eye_radius_attr} as self.pymel_limbs.eye_radius, '
                f'got {self.limb.attribute.eye_radius}')

    def create_control_attributes(self):
        """
                Create eye radius and locator size control attributes on eye_loc
                """
        self.limb.attribute.add(SeparatorAttr('eye_controls'))
        eye_radius_model_attribute = LimbAttribute.EYE_RADIUS
        eye_radius_model_attribute.dv = self.limb.radius
        eye_radius_attr = self.limb.attribute.add(eye_radius_model_attribute)
        self._check_eye_radius_attr(eye_radius_attr)
        self.limb.elements.connect.connect_attr(LimbAttribute.RADIUS,
                                                LimbAttribute.EYE_RADIUS)
        self.limb.attribute.add(LimbAttribute.LOC_SIZE)
