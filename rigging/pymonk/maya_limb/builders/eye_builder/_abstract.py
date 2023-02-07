from smks_core.logging import LOGGER, SPACE
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder import core
import pymel.core as pm
from smks_core.utils.maya import uvs
from smks_core.rigging import safe_duplicate
# from smks_core.utils.python.properties import ctrl_property


class EyeBuilder(core.Core):
    # delete_history = ctrl_property('delete_history', '')

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, eye_builder):
        super(EyeBuilder, self).__init__(eye_builder)
        self._eye_builder = eye_builder

        # Eyeball
        self.default_eyeball_ratio = eye_builder.default_eyeball_ratio
        self.default_eyeball_sections = eye_builder.default_eyeball_sections
        # self.eyeball_color = eye_builder.eyeball_color

        # Iris
        self.default_iris_radius = eye_builder.default_iris_radius
        self.default_iris_fade = eye_builder.default_iris_fade
        self.default_iris_radius_offset = eye_builder.default_iris_radius_offset
        self.default_iris_inner_depth = eye_builder.default_iris_inner_depth
        self.default_iris_outer_depth = eye_builder.default_iris_outer_depth
        self.default_iris_width = eye_builder.default_iris_width
        self.default_iris_height = eye_builder.default_iris_height

    @property
    def eye_builder(self):
        return self._eye_builder

    @property
    def pymel_limb(self):
        return self.eye_builder.pymel_limb

    # multiple items properties
    @property
    def eyeball_loft_build_crvs(self):
        return self.pymel_limb.get_connected_elements(
            'eyeball_loft_build_crvs')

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
            source_shape=self.controller.get_source_shape(source_msh),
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
