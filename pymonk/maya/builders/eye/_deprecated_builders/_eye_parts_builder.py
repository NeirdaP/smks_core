import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.rigging.safe_duplicate import safe_duplicate
from smks_core.maya.nodes.shapes.uvs import transferUV

from smks_core.pymonk.maya.builders.eye._deprecated_builders.\
    deprecated_core_eye_builder import DeprecatedCoreEyeBuilder
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_models.limb_model_properties import item_limb_property


class _EyePartsBuilder(DeprecatedCoreEyeBuilder):
    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def pupil_radius_pymel_limb_attr(self):
        # return self.model.pupil_radius
        return self.limb.attribute.get(AttributeRegistry.PUPIL_RADIUS)

    @property
    def pupil_depth_pymel_limb_attr(self):
        # return self.model.pupil_depth
        return self.limb.attribute.get(AttributeRegistry.PUPIL_DEPTH)

    @property
    def pupil_width_pymel_limb_attr(self):
        # return self.model.pupil_width
        return self.limb.attribute.get(AttributeRegistry.PUPIL_WIDTH)

    @property
    def pupil_height_pymel_limb_attr(self):
        # return self.model.pupil_height
        return self.limb.attribute.get(AttributeRegistry.PUPIL_HEIGHT)

    @property
    def iris_radius_offset_pymel_limb_attr(self):
        # return self.model.iris_radius_offset
        return self.limb.attribute.get(AttributeRegistry.IRIS_RADIUS_OFFSET)

    @property
    def iris_inner_depth_pymel_limb_attr(self):
        # return self.model.iris_inner_depth
        return self.limb.attribute.get(AttributeRegistry.IRIS_INNER_DEPTH)

    @property
    def iris_outer_depth_pymel_limb_attr(self):
        # return self.model.iris_outer_depth
        return self.limb.attribute.get(AttributeRegistry.IRIS_OUTER_DEPTH)

    @property
    def iris_width_pymel_limb_attr(self):
        # return self.model.iris_width
        return self.limb.attribute.get(AttributeRegistry.IRIS_WIDTH)

    @property
    def iris_height_pymel_limb_attr(self):
        return self.limb.attribute.get(AttributeRegistry.IRIS_HEIGHT)

    # multiple items properties
    @property
    def eyeball_loft_build_crvs(self):
        return self.limb.elements.get_multi('eyeball_loft_build_crvs')

    @property
    def real_specular_radius_system_grp_attr(self):
        return self.system_grp.specular_radius

    eyeball_revolve_crv = item_limb_property(
            AttributeRegistry.EYEBALL_REVOLVE_CRV, None)
    system_msh = item_limb_property(AttributeRegistry.SYSTEM_MSH, None)
    pupil_revolve_surf = item_limb_property(
            AttributeRegistry.PUPIL_REVOLVE_SURF, None)

    def _check_uv_geometies(self):
        source_msh = self.limb.elements.uv_msh
        dest_meshes = [self.msh]
        if not source_msh:
            raise RuntimeError('Unable to get source mesh')

        if not dest_meshes:
            raise RuntimeError('Unable to get destination meshes')
        return source_msh, dest_meshes

    def _assign_ffd(self):
        pm.lattice(self.ffd, e=True, g=self.msh)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def get_color(self, name):
        return self.colors.get(name)

    def create_rig(self):
        raise DeprecationWarning('please use _BaseEyePartRigBuilder.build() '
                                 'method from now on.')
        # self._bind_skin()
        # self._create_part_anim()

    def add_ffd(self):
        self._assign_ffd()

    def edit_uvs(self):
        self.limb.elements.uv_msh = safe_duplicate(self.msh, suffix='uv_msh')
        pm.parent(self.uv_msh, self.uv_msh_grp)

    def update_uvs(self, sample_space=4, transfer_uvs=1):
        source_msh, dest_meshes = self._check_uv_geometies()
        self.delete_history = True
        transferUV(
                source_transform=self.get_source_shape(source_msh),
                dest_transforms=self.anim.get_destination_shapes(dest_meshes),
                transferUVs=transfer_uvs, sample_space=sample_space,
                delete_history=self.delete_history)

    def delete_uv_msh(self):
        try:
            pm.delete(self.limb.elements.uv_msh)
        except pm.MayaNodeError:
            LOGGER.info(f'{self.limb.name} uv_msh deleted.')
        finally:
            self.limb.elements.uv_msh = ''
