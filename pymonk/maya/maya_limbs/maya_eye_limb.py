from typing import List

from pymel.core import Attribute
from pymel.core.nodetypes import Joint, Transform, Revolve, Loft

from smks_core.pymonk.limbs.settings.body_limbs import Eye
from smks_core.pymonk.maya.builders.limb_initializers.eye_limb_initializer\
    import EyeLimbInitializer
from smks_core.pymonk.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


class MayaEyeLimb(MayaLimb):

    @property
    def default_settings(self) -> Eye:
        return super().default_settings

    @property
    def eye_radius_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.EYE_RADIUS)

    @property
    def loc_size_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.LOC_SIZE)

    @property
    def definition(self) -> Attribute:
        return self.attribute.get_value(EyeLimbAttribute.DEFINITION)

    @property
    def eye_skin(self) -> Joint:
        return self.elements.get_single(EyeLimbAttribute.EYE_SKIN)

    @property
    def revolved_surf_grp(self) -> Transform:
        return self.get_single(EyeLimbAttribute.REVOLVE_SURF_GRP)

    @property
    def loft_build_crv_grp(self) -> Transform:
        return self.get_single(EyeLimbAttribute.LOFT_BUILD_CRV_GRP)

    @property
    def lofted_surf_grp(self) -> Transform:
        return self.get_single(EyeLimbAttribute.LOFTED_SURF_GRP)

    @property
    def revolve_build_crv_grp(self) -> Transform:
        return self.get_single(EyeLimbAttribute.REVOLVE_BUILD_CRV_GRP)

    @property
    def eyeball_revolve_crv(self) -> Transform:
        return self.get_single(EyeLimbAttribute.EYEBALL_REVOLVE_CRV)

    @property
    def eyeball_revolve_crv_node(self) -> Revolve:
        return self.get_single(EyeLimbAttribute.EYEBALL_REVOLVE_CRV_NODE)

    @property
    def eyeball_revolve_surf(self):
        return self.get_single(EyeLimbAttribute.EYEBALL_REVOLVE_SURF)

    @property
    def eyeball_loft_build_crvs(self) -> List[Transform]:
        return self.elements.get_multi(EyeLimbAttribute.EYEBALL_LOFT_BUILD_CRVS)

    @property
    def build_surf_grp(self) -> Transform:
        return self.get_single(EyeLimbAttribute.BUILD_SURF_GRP)

    @property
    def pupil_revolve_surf(self) -> Attribute:
        return self.get_single(EyeLimbAttribute.PUPIL_REVOLVE_SURF)

    @property
    def iris_inner_depth_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_INNER_DEPTH)

    @property
    def iris_fade_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_FADE)

    @property
    def iris_outer_depth_pymel_limb_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_OUTER_DEPTH)

    @property
    def iris_radius_offset_pymel_limb_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_RADIUS_OFFSET)

    @property
    def iris_height_pymel_limb_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_HEIGHT)

    @property
    def iris_width_pymel_limb_attr(self) -> Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_WIDTH)

    @property
    def iris_system_outer_loft_build_crv(self) -> Transform:
        return self.get_single(EyeLimbAttribute.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV)

    @property
    def iris_system_outer_loft_build_crv_node(self) -> Loft:
        return self.get_single(
                EyeLimbAttribute.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV_NODE)

    @property
    def cornea_msh(self) -> Transform:
        return self.get_single(EyeLimbAttribute.CORNEA_MSH)

    @property
    def eyeball_msh(self) -> Transform:
        return self.get_single(EyeLimbAttribute.EYEBALL_MSH)

    @property
    def iris_msh(self) -> Transform:
        return self.get_single(EyeLimbAttribute.IRIS_MSH)

    @property
    def pupil_msh(self) -> Transform:
        return self.get_single(EyeLimbAttribute.PUPIL_MSH)

    @property
    def specular_msh(self) -> Transform:
        return self.get_single(EyeLimbAttribute.SPECULAR_MSH)

    def initialize(self, limb_settings: Eye):
        return EyeLimbInitializer(self, limb_settings)

