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
    global_setup_grp = item_root_limb_property('global_setup_grp', None)
    global_msh_grp = item_root_limb_property('global_msh_grp', None)
    global_root_grp = item_root_limb_property('global_root_grp', None)
    revolve_build_crv_grp = item_limb_property('revolve_build_crv_grp', None)
    revolved_surf_grp = item_limb_property('revolved_surf_grp', None)
    loft_build_crv_grp = item_limb_property('loft_build_crv_grp', None)
    system_grp = item_limb_property('system_grp', None)
    system_msh_grp = item_limb_property('system_msh_grp', None)
    msh_grp = item_limb_property('msh_grp', None)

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

    @property
    def eyeball_ratio_attr(self):
        return self.pymel_limb.eyeball_ratio

    @property
    def eyeball_radius_attr(self):
        return self.system_grp.eyeball_radius

    @property
    def eyeball_tip_attr(self):
        return self.system_grp.eyeball_tip

    @property
    def eyeball_aperture_attr(self):
        return self.system_grp.eyeball_aperture

    @property
    def pupil_radius_attr(self):
        return self.pymel_limb.pupil_radius

    @property
    def pupil_depth_attr(self):
        return self.pymel_limb.pupil_depth

    @property
    def pupil_width_attr(self):
        return self.pymel_limb.pupil_width

    @property
    def pupil_height_attr(self):
        return self.pymel_limb.pupil_height

    @property
    def iris_radius_attr(self):
        return self.pymel_limb.iris_radius

    @property
    def iris_fade_attr(self):
        return self.pymel_limb.iris_fade

    @property
    def iris_radius_offset_attr(self):
        return self.pymel_limb.iris_radius_offset

    @property
    def iris_inner_depth_attr(self):
        return self.pymel_limb.iris_inner_depth

    @property
    def iris_outer_depth_attr(self):
        return self.pymel_limb.iris_outer_depth

    @property
    def iris_width_attr(self):
        return self.pymel_limb.iris_width

    @property
    def iris_height_attr(self):
        return self.pymel_limb.iris_height

    @property
    def iris_system_radius_attr(self):
        return self.system_grp.iris_system_radius

    @property
    def iris_depth_min_attr(self):
        return self.system_grp.iris_depth_min

    @property
    def iris_depth_max_attr(self):
        return self.system_grp.iris_depth_max

    @property
    def specular_depth_ratio_attr(self):
        return self.pymel_limb.specular_depth_ratio

    # multiple items properties
    @property
    def eyeball_loft_build_crvs(self):
        return self.pymel_limb.get_connected_elements(
            'eyeball_loft_build_crvs')

    @property
    def specular_depth_attr(self):
        return self.system_grp.specular_depth

    @property
    def specular_radius_attr(self):
        return self.pymel_limb.specular_radius

    eyeball_revolve_crv = item_limb_property('eyeball_revolve_crv', None)
    eyeball_revolve_crv_node = item_limb_property(
        'eyeball_revolve_crv_node', None)
    eyeball_revolve_surf = item_limb_property('eyeball_revolve_surf', None)
    system_msh = item_limb_property('system_msh', None)

    pupil_revolve_surf = item_limb_property('pupil_revolve_surf')

    def _check_uv_geometies(self):
        source_msh = self.uv_msh
        LOGGER.debug('{}source_msh (part.uv_msh): {}'.format(
            SPACE * 2, source_msh))

        dest_meshes = [self.msh]
        LOGGER.debug('{}dest_meshes ([part.msh]): {}'.format(
            SPACE * 2, dest_meshes))
        if not source_msh:
            raise RuntimeError('Unable to get source mesh')

        if not dest_meshes:
            raise RuntimeError('Unable to get destination meshes')
        return (source_msh, dest_meshes)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def _bind_skin(self):
        pm.skinCluster(
            self.eye_skin, self.system_msh, maximumInfluences=1,
            obeyMaxInfluences=True)

    def create_rig(self):
        LOGGER.debug('Creating rig {}'.format(self.name))
        self._bind_skin()

    def _assign_ffd(self):
        LOGGER.info('self.ffd: {}'.format(self.ffd))
        LOGGER.info('self.msh: {}'.format(self.msh))
        pm.lattice(self.ffd, e=True, g=self.msh)

    def add_ffd(self):
        LOGGER.debug('Adding Ffd {}'.format(self.name))
        self._assign_ffd()

    def edit_uvs(self):
        LOGGER.debug('Creating {} uv_msh ...'.format(self.name))
        self.uv_msh = safe_duplicate.safe_duplicate(
            self.msh, suffix='uv_msh')
        LOGGER.debug('{}Parenting uv_msh {} to uv_msh_grp {}'.format(
            SPACE, self.uv_msh, self.uv_msh_grp))
        pm.parent(self.uv_msh, self.uv_msh_grp)

    def update_uvs(self, sample_space=4, transfer_uvs=1):
        source_msh, dest_meshes = self._check_uv_geometies()
        self.delete_history = True
        uvs.transferUV(
            source_shape=self.get_source_shape(source_msh),
            dest_shapes=self.controller.get_destination_shapes(dest_meshes),
            transferUVs=transfer_uvs,
            sample_space=sample_space,
            delete_history=self.delete_history)

    def delete_uv_msh(self):
        try:
            pm.delete(self.uv_msh)
        except pm.MayaNodeError:
            LOGGER.info('{} uv_msh deleted.'.format(self.name))
        finally:
            self.uv_msh = ''

    def get_color(self, name):
        return self.colors.get(name)

    def create(self):
        raise NotImplementedError('Please make sure to implement create method')
