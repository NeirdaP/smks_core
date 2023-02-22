from smks_core.logging import LOGGER, SPACE
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder import core
import pymel.core as pm
from smks_core.utils.maya import uvs
from smks_core.rigging import safe_duplicate
# from smks_core.utils.python.properties import ctrl_property
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property


class EyeBuilder(core.Core):
    # delete_history = ctrl_property('delete_history', '')

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, pymel_limb, limb_settings):
        super(EyeBuilder, self).__init__(pymel_limb, limb_settings)
        # self._eye_builder = eye_builder

        # Eyeball
        self.default_eyeball_ratio = limb_settings.default_eyeball_ratio
        self.default_eyeball_sections = limb_settings.default_eyeball_sections
        # self.eyeball_color = eye_builder.eyeball_color

        # Iris
        self.default_iris_radius = limb_settings.default_iris_radius
        self.default_iris_fade = limb_settings.default_iris_fade
        self.default_iris_radius_offset = limb_settings.default_iris_radius_offset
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

    # @property
    # def eye_builder(self):
    #     return self._eye_builder
    #
    # @property
    # def pymel_limb(self):
    #     return self.eye_builder.pymel_limb

    # Attributes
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
    def create_rig(self):
        LOGGER.debug('Creating rig {}'.format(self.name))
        self._bind_skin()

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
