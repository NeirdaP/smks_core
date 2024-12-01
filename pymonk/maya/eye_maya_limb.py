
from smks_core.pymonk.maya.maya_limb import MayaLimb
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry


class EyeMayaLimb(MayaLimb):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)

    @property
    def eye_radius_attr(self):
        return self.attribute.get(AttributeRegistry.EYE_RADIUS)
