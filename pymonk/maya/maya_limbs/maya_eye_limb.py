from pymel.core import Attribute
from pymel.core.nodetypes import Joint, Transform, Revolve

from smks_core.pymonk.limbs.settings.body_limbs import Eye
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.maya.builders.limb_initializers.eye_limb_initializer\
    import EyeLimbInitializer
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


class MayaEyeLimb(MayaLimb):
    @property
    def default_settings(self) -> Eye:
        return super().default_settings

    @property
    def eye_radius_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.EYE_RADIUS)

    @property
    def system_msh_grp(self) -> Transform:
        return self.get_single(LimbAttribute.SYSTEM_MSH_GRP)

    @property
    def loc_size_attr(self) -> Attribute:
        return self.attribute.get(LimbAttribute.LOC_SIZE)

    @property
    def definition(self) -> Attribute:
        return self.attribute.get_value(LimbAttribute.DEFINITION)

    def initialize(self, limb_settings: LimbSettings):
        return EyeLimbInitializer(self, limb_settings)

    @property
    def eye_skin(self) -> Joint:
        return self.elements.get_single(LimbAttribute.EYE_SKIN)

    @property
    def aim_anim(self) -> Transform:
        return self.elements.get_single(LimbAttribute.AIM_ANIM)

    @property
    def anim_offset_grp(self) -> Transform:
        return self.get_single(LimbAttribute.ANIM_OFFSET_GRP)

    @property
    def revolved_surf_grp(self) -> Transform:
        return self.get_single(LimbAttribute.REVOLVE_SURF_GRP)

    @property
    def loft_build_crv_grp(self) -> Transform:
        return self.get_single(LimbAttribute.LOFT_BUILD_CRV_GRP)

    @property
    def lofted_surf_grp(self) -> Transform:
        return self.get_single(LimbAttribute.LOFTED_SURF_GRP)

    @property
    def revolve_build_crv_grp(self) -> Transform:
        return self.get_single(LimbAttribute.REVOLVE_BUILD_CRV_GRP)

    @property
    def eyeball_revolve_crv(self) -> Transform:
        return self.get_single(LimbAttribute.EYEBALL_REVOLVE_CRV)

    @property
    def eyeball_revolve_crv_node(self) -> Revolve:
        return self.get_single(LimbAttribute.EYEBALL_REVOLVE_CRV_NODE)

    @property
    def build_surf_grp(self) -> Transform:
        return self.get_single(LimbAttribute.BUILD_SURF_GRP)
