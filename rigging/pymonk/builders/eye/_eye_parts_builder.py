from abc import abstractmethod

from smks_core.logging import LOGGER
import pymel.core as pm

from smks_core.rigging.pymonk.builders.eye.core_builder import CoreEyeBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.utils.maya import uvs
from smks_core.rigging import safe_duplicate
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property

class _EyePartsBuilder(CoreEyeBuilder):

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

    # multiple items properties
    @property
    def eyeball_loft_build_crvs(self):
        return self.pymel_limb.get_connected_elements(
            'eyeball_loft_build_crvs')

    @property
    def eyeball_aperture_system_grp_attr(self):
        return self.system_grp.eyeball_aperture

    @property
    def real_specular_radius_system_grp_attr(self):
        return self.system_grp.specular_radius

    eyeball_revolve_crv = item_limb_property(Ae.EYEBALL_REVOLVE_CRV, None)
    eyeball_revolve_crv_node = item_limb_property(
        Ae.EYEBALL_REVOLVE_CRV_NODE, None)
    eyeball_revolve_surf = item_limb_property(Ae.EYEBALL_REVOLVE_SURF, None)
    system_msh = item_limb_property(Ae.SYSTEM_MSH, None)

    pupil_revolve_surf = item_limb_property(Ae.PUPIL_REVOLVE_SURF, None)

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _check_uv_geometies(self):
        source_msh = self.uv_msh
        dest_meshes = [self.msh]
        if not source_msh:
            raise RuntimeError('Unable to get source mesh')

        if not dest_meshes:
            raise RuntimeError('Unable to get destination meshes')
        return source_msh, dest_meshes

    def _assign_ffd(self):
        pm.lattice(self.ffd, e=True, g=self.msh)

    def _bind_skin(self):
        pm.skinCluster(self.eye_skin, self.system_msh,
                       maximumInfluences=1, obeyMaxInfluences=True)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def get_color(self, name):
        return self.colors.get(name)

    def create_rig(self):
        self._bind_skin()
        self._create_part_anim()

    def add_ffd(self):
        self._assign_ffd()

    def edit_uvs(self):
        self.uv_msh = safe_duplicate.safe_duplicate(self.msh, suffix='uv_msh')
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
            LOGGER.info(f'{self.name} uv_msh deleted.')
        finally:
            self.uv_msh = ''

    @abstractmethod
    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(
            normal=self.aim_vector,
            n=self._get_name('controller', self.name))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(self.eyeball_aperture_system_grp_attr,
                       self.anim_node.radius)
        # self.anim.overrideEnabled.set(True)
        # self.anim.overrideDisplayType.set(1)
