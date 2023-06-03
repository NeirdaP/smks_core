from abc import abstractmethod

from smks_core.logging import LOGGER, SPACE
from smks_core.rigging.pymonk.maya_limb.builders.eye import core
import pymel.core as pm
from smks_core.utils.maya import uvs
from smks_core.rigging import safe_duplicate
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property


class EyePartsBuilder(core.Core):
    @property
    def eyeball_ratio_pymel_limb_attr(self):
        return self.pymel_limb.eyeball_ratio

    @property
    def pupil_radius_pymel_limb_attr(self):
        return self.pymel_limb.pupil_radius

    @property
    def pupil_depth_pymel_limb_attr(self):
        return self.pymel_limb.pupil_depth

    @property
    def pupil_width_pymel_limb_attr(self):
        return self.pymel_limb.pupil_width

    @property
    def pupil_height_pymel_limb_attr(self):
        return self.pymel_limb.pupil_height

    @property
    def iris_radius_pymel_limb_attr(self):
        return self.pymel_limb.iris_radius

    @property
    def iris_fade_pymel_limb_attr(self):
        return self.pymel_limb.iris_fade

    @property
    def iris_radius_offset_pymel_limb_attr(self):
        return self.pymel_limb.iris_radius_offset

    @property
    def iris_inner_depth_pymel_limb_attr(self):
        return self.pymel_limb.iris_inner_depth

    @property
    def iris_outer_depth_pymel_limb_attr(self):
        return self.pymel_limb.iris_outer_depth

    @property
    def iris_width_pymel_limb_attr(self):
        return self.pymel_limb.iris_width

    @property
    def iris_height_pymel_limb_attr(self):
        return self.pymel_limb.iris_height

    @property
    def specular_radius_pymel_limb_attr(self):
        return self.pymel_limb.specular_radius

    @property
    def specular_depth_ratio_pymel_limb_attr(self):
        return self.pymel_limb.specular_depth_ratio

    # multiple items properties
    @property
    def eyeball_loft_build_crvs(self):
        return self.pymel_limb.get_connected_elements(
            'eyeball_loft_build_crvs')

    @property
    def real_iris_radius_system_grp_attr(self):
        return self.system_grp.iris_system_radius

    @property
    def real_eyeball_radius_system_grp_attr(self):
        return self.system_grp.eyeball_radius

    @property
    def eyeball_tip_system_grp_attr(self):
        return self.system_grp.eyeball_tip

    @property
    def eyeball_aperture_system_grp_attr(self):
        return self.system_grp.eyeball_aperture

    @property
    def iris_depth_min_system_grp_attr(self):
        return self.system_grp.iris_depth_min

    @property
    def iris_depth_max__system_grp_attr(self):
        return self.system_grp.iris_depth_max

    @property
    def real_pupil_radius_system_grp_attr(self):
        return self.system_grp.pupil_radius

    @property
    def specular_depth_system_grp_attr(self):
        return self.system_grp.specular_depth

    @property
    def real_specular_radius_system_grp_attr(self):
        return self.system_grp.specular_radius

    eyeball_revolve_crv = item_limb_property('eyeball_revolve_crv', None)
    eyeball_revolve_crv_node = item_limb_property(
        'eyeball_revolve_crv_node', None)
    eyeball_revolve_surf = item_limb_property('eyeball_revolve_surf', None)
    system_msh = item_limb_property('system_msh', None)

    pupil_revolve_surf = item_limb_property('pupil_revolve_surf')

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, pymel_limb, limb_settings, global_builder):
        super(EyePartsBuilder, self).__init__(
            pymel_limb, limb_settings, global_builder)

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

    def _assign_ffd(self):
        LOGGER.debug('self.ffd: {}'.format(self.ffd))
        LOGGER.debug('self.msh: {}'.format(self.msh))
        pm.lattice(self.ffd, e=True, g=self.msh)

    def _bind_skin(self):
        pm.skinCluster(
            self.eye_skin, self.system_msh, maximumInfluences=1,
            obeyMaxInfluences=True)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def get_color(self, name):
        return self.colors.get(name)

    def create_rig(self):
        LOGGER.debug('Creating rig {}'.format(self.name))
        self._bind_skin()
        self._create_part_anim()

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
            source_transform=self.get_source_shape(source_msh),
            dest_transforms=self.controller.get_destination_shapes(dest_meshes),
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

    @abstractmethod
    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(
            normal=self.aim_vector,
            n=self._get_name('controller', self.name))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(self.eyeball_aperture_system_grp_attr, self.anim_node.radius)
        # self.anim.overrideEnabled.set(True)
        # self.anim.overrideDisplayType.set(1)
