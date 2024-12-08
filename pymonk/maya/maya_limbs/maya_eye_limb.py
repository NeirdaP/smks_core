from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.maya.builders.limb_initializers.eye_limb_initializer\
    import EyeLimbInitializer
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


class MayaEyeLimb(MayaLimb):
    def __init__(self, maya_limb_model):
        super().__init__(maya_limb_model)

    @property
    def eye_radius_attr(self):
        return self.attribute.get(LimbAttribute.EYE_RADIUS)

    @property
    def loc_size_attr(self):
        return self.attribute.get(LimbAttribute.LOC_SIZE)

    def initialize(self, limb_settings: LimbSettings):
        return EyeLimbInitializer(self, limb_settings)
