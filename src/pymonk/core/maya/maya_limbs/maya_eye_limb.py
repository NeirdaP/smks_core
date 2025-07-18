from typing import List

import pymel.core as pm

from smks_core.src.pymonk.core.limbs.settings.body_limbs import Eye
from smks_core.src.pymonk.core.maya.builders.limb_initializers.\
    eye_limb_initializer import EyeLimbInitializer
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


class MayaEyeLimb(MayaLimb):

    @property
    def default_settings(self) -> Eye:
        return super().default_settings

    @property
    def eye_radius_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.EYE_RADIUS)

    @property
    def loc_size_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.LOC_SIZE)

    @property
    def definition(self) -> pm.Attribute:
        return self.attribute.get_value(EyeLimbAttribute.DEFINITION)

    @property
    def eye_system_skin(self) -> pm.PyNode:
        """
        Returns:
            skin joints that stands at the origin and rotates either as the
            aim joint of the fk controller, defined by switch ik-fk state.
        """
        return self.elements.get_single(EyeLimbAttribute.EYE_SYSTEM_SKIN)

    @property
    def revolved_surf_grp(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.REVOLVE_SURF_GRP)

    @property
    def loft_build_crv_grp(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.LOFT_BUILD_CRV_GRP)

    @property
    def lofted_surf_grp(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.LOFTED_SURF_GRP)

    @property
    def revolve_build_crv_grp(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.REVOLVE_BUILD_CRV_GRP)

    @property
    def eyeball_revolve_crv(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.EYEBALL_REVOLVE_CRV)

    @property
    def eyeball_revolve_crv_node(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.EYEBALL_REVOLVE_CRV_NODE)

    @property
    def eyeball_revolve_surf(self):
        return self.get_single(EyeLimbAttribute.EYEBALL_REVOLVE_SURF)

    @property
    def eyeball_loft_build_crvs(self) -> List[pm.PyNode]:
        return self.elements.get_multi(EyeLimbAttribute.EYEBALL_LOFT_BUILD_CRVS)

    @property
    def build_surf_grp(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.BUILD_SURF_GRP)

    @property
    def pupil_revolve_surf(self) -> pm.Attribute:
        return self.get_single(EyeLimbAttribute.PUPIL_REVOLVE_SURF)

    @property
    def iris_inner_depth_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_INNER_DEPTH)

    @property
    def iris_fade_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_FADE)

    @property
    def iris_outer_depth_pymel_limb_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_OUTER_DEPTH)

    @property
    def iris_radius_offset_pymel_limb_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_RADIUS_OFFSET)

    @property
    def iris_height_pymel_limb_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_HEIGHT)

    @property
    def iris_width_pymel_limb_attr(self) -> pm.Attribute:
        return self.attribute.get(EyeLimbAttribute.IRIS_WIDTH)

    @property
    def iris_system_outer_loft_build_crv(self) -> pm.PyNode:
        return self.get_single(
                EyeLimbAttribute.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV)

    @property
    def iris_system_outer_loft_build_crv_node(self) -> pm.PyNode:
        return self.get_single(
                EyeLimbAttribute.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV_NODE)

    @property
    def cornea_msh(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.CORNEA_MSH)

    @property
    def eyeball_msh(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.EYEBALL_MSH)

    @property
    def iris_msh(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.IRIS_MSH)

    @property
    def pupil_msh(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.PUPIL_MSH)

    @property
    def specular_msh(self) -> pm.PyNode:
        return self.get_single(EyeLimbAttribute.SPECULAR_MSH)

    @property
    def user_settings_attributes(self):
        return (LimbAttribute.USER_SETTINGS +
                EyeLimbAttribute.EYE_USER_SETTINGS)

    def initialize(self, limb_settings: Eye):
        return EyeLimbInitializer(self, limb_settings)
