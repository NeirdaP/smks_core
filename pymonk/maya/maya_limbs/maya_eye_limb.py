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
    def system_msh_grp(self):
        return self.get_single(LimbAttribute.SYSTEM_MSH_GRP)

    @property
    def loc_size_attr(self):
        return self.attribute.get(LimbAttribute.LOC_SIZE)

    @property
    def definition(self):
        return self.attribute.get_value(LimbAttribute.DEFINITION)

    def initialize(self, limb_settings: LimbSettings):
        return EyeLimbInitializer(self, limb_settings)

    @property
    def eye_skin(self):
        return self.elements.get_single(LimbAttribute.EYE_SKIN)

    @property
    def aim_anim(self):
        return self.elements.get_single(LimbAttribute.AIM_ANIM)

    @property
    def anim_offset_grp(self):
        return self.get_single(LimbAttribute.ANIM_OFFSET_GRP)
