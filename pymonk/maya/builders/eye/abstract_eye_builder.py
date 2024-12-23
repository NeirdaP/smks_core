from typing import List

from smks_core.logging import LOGGER

from smks_core.pymonk.maya.builders.abstract_builder import AbstractBuilder

from smks_core.pymonk.limbs.settings.body_limbs import Eye
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class AbstractEyeBuilder(AbstractBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        settings = self.limb.default_settings

        assert isinstance(settings, Eye), (
            f'Expected limb_settings of type LimbSettings, got: '
            f'{settings} of type: {type(settings)}.')

        # Eye
        self.default_radius = settings.default_radius
        # Eyeball
        self.default_eyeball_sections = settings.default_eyeball_sections
        self.default_eyeball_ratio = settings.default_eyeball_ratio
        # Iris
        self.default_iris_radius = settings.default_iris_radius
        self.default_iris_fade = settings.default_iris_fade
        self.default_iris_radius_offset = settings.default_iris_radius_offset
        self.default_iris_inner_depth = settings.default_iris_inner_depth
        self.default_iris_outer_depth = settings.default_iris_outer_depth
        self.default_iris_width = settings.default_iris_width
        self.default_iris_height = settings.default_iris_height
        # Pupil
        self.default_pupil_radius = settings.default_pupil_radius
        self.default_pupil_depth = settings.default_pupil_depth
        self.default_pupil_width = settings.default_pupil_width
        self.default_pupil_height = settings.default_pupil_height
        # Specular
        self.default_specular_radius = settings.default_specular_radius
        self.default_specular_depth_ratio = (
            settings.default_specular_depth_ratio)
        self.default_specular_voffset = settings.default_specular_voffset
        self.default_specular_hoffset = settings.default_specular_hoffset

        # Default Colors
        self.cornea_transparency = settings.cornea_transparency

        self.center_item = self.limb.model

    # system_grp = item_limb_property(LimbAttribute.SYSTEM_GRP, None)
    #
    #
    # msh_grp = item_limb_property(LimbAttribute.MSH_GRP, None)
    # eye_placement_null = item_limb_property(LimbAttribute.EYE_PLACEMENT_NULL, None)
    #
    # anim_grp = item_limb_property(LimbAttribute.ANIM_GRP, None)
    # skin_grp = item_limb_property(LimbAttribute.SKIN_GRP, None)
    # build_grp = item_limb_property(LimbAttribute.BUILD_GRP, None)
    # build_crv_grp = item_limb_property(LimbAttribute.BUILD_CRV_GRP, None)
    #
    # lofted_surf_grp = item_limb_property(LimbAttribute.LOFTED_SURF_GRP, None)
    # uv_msh_grp = item_limb_property(LimbAttribute.UV_MSH_GRP, None)

    # rigging nodes
    # ffd = item_limb_property(LimbAttribute.FFD, None)

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def system_msh_grp(self):
        return self.limb.system_msh_grp
