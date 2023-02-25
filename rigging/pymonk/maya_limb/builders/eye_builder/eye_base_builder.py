import pymel.core as pm

from smks_core.logging import LOGGER, SPACE
# from smks_core.rigging.pymonk.maya_limb.builders.rig_builder import RigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.base_builder import BaseBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging import safe_duplicate
from smks_core.utils.maya import uvs
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class EyeBaseBuilder(BaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeBaseBuilder, self).__init__(pymel_limb, limb_settings)

        LOGGER.info('Using {} as self.eye_loc...'.format(pymel_limb))

        self.radius = self.pymel_limb.radius.get()

        self.definition = limb_settings.definition

        # Eye
        self.default_radius = limb_settings.default_radius
        # Eyeball
        self.default_eyeball_sections = limb_settings.default_eyeball_sections
        self.default_eyeball_ratio = limb_settings.default_eyeball_ratio
        # Iris
        self.default_iris_radius = limb_settings.default_iris_radius
        self.default_iris_fade = limb_settings.default_iris_fade
        self.default_iris_radius_offset = \
            limb_settings.default_iris_radius_offset
        self.default_iris_inner_depth = limb_settings.default_iris_inner_depth
        self.default_iris_outer_depth = limb_settings.default_iris_outer_depth
        self.default_iris_width = limb_settings.default_iris_width
        self.default_iris_height = limb_settings.default_iris_height
        # Pupil
        self.default_pupil_radius = limb_settings.default_pupil_radius
        self.default_pupil_depth = limb_settings.default_pupil_depth
        self.default_pupil_width = limb_settings.default_pupil_width
        self.default_pupil_height = limb_settings.default_pupil_height
        # Specular
        self.default_specular_radius = limb_settings.default_specular_radius
        self.default_specular_depth_ratio = \
            limb_settings.default_specular_depth_ratio
        self.default_specular_voffset = limb_settings.default_specular_voffset
        self.default_specular_hoffset = limb_settings.default_specular_hoffset

        # Default Colors
        self.cornea_transparency = limb_settings.cornea_transparency

        # Shader Colors
        self.colors = limb_settings.colors

        self.center_item = pymel_limb

        # self._current_eye_loc = None
        # self._initialize()

    # def get_name(self, core_name, item_type, side=None, extra_part=''):
    #     """
    #     Common method to get any new created item's name according to defined
    #     naming convention.
    #     """
    #     return self.naming_convention.get_name(
    #         core_name, item_type, side=side, extra_part=extra_part)
    # groups
    # global_setup_grp = item_root_limb_property('global_setup_grp', None)
    # global_msh_grp = item_root_limb_property('global_msh_grp', None)
    # global_root_grp = item_root_limb_property('global_root_grp', None)
    revolve_build_crv_grp = item_limb_property('revolve_build_crv_grp', None)
    revolved_surf_grp = item_limb_property('revolved_surf_grp', None)
    loft_build_crv_grp = item_limb_property('loft_build_crv_grp', None)
    system_grp = item_limb_property('system_grp', None)
    system_msh_grp = item_limb_property('system_msh_grp', None)
    msh_grp = item_limb_property('msh_grp', None)

    eye_placement_null = item_limb_property('eye_placement_null', None)

    aim_anim = item_limb_property('aim_anim', None)
    anim_grp = item_limb_property('anim_grp', None)
    skin_grp = item_limb_property('skin_grp', None)
    build_grp = item_limb_property('build_grp', None)
    build_crv_grp = item_limb_property('build_crv_grp', None)
    build_surf_grp = item_limb_property('build_surf_grp', None)
    lofted_surf_grp = item_limb_property('lofted_surf_grp', None)
    uv_msh_grp = item_limb_property('uv_msh_grp', None)

    # rigging nodes
    eye_skin = item_limb_property('eye_skin', None)
    ffd = item_limb_property('ffd', None)

    @property
    def name(self):
        return self.__class__.__name__.lower()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create(self):
        raise NotImplementedError('Please make sure to implement create method')
