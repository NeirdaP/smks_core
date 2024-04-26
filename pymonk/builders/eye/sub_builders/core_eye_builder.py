import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.maya.attributes.duplicate import duplicate_attribute
from smks_core.maya.attributes.report import report_attributes

from smks_core.maya.axes import AXES

from smks_core.maya.rigging.blendshape_tools import add_output_blendshape

from smks_core.maya.shaders import assign_lambert
from smks_core.maya.shapes import MayaShapes

from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)

from smks_core.pymonk.builders.eye.abstract_eye_builder import (
    AbstractEyeBuilder)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators import(
    unlock_model)
from smks_core.pymonk.exceptions import (NodeOperationError,
                                         EditUvAlreadyActiveError, )


class CoreEyeBuilder(AbstractEyeBuilder):

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES = {Ae.SYSTEM_NODES, Ae.GLOBAL_GROUPS}

        self.center_item = None

        # get width axis that is different from aim_vector and up_vector
        self.width_axis_name = [axis for axis in AXES if axis not in (
            self.aim_vector_name, self.up_vector_name)][0]

        self._system_msh = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    # Attributes
    @property
    def global_builder(self):
        return self._global_builder

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___
    @property
    def system_msh(self):
        return self._system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self._system_msh = system_msh

    # @property
    # def eye_radius_attr(self):
    #     return self.get_attribute(Ae.EYE_RADIUS)

    # @property
    # def eye_radius(self):
    #     return self.get_attribute_value(Ae.EYE_RADIUS)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    # def _create_anim_grp(self):
    #     try:
    #         return self.anim_grp
    #     except PymelLimbAttributeError as e:
    #         LOGGER.warning(str(e))
    #         LOGGER.debug('Creating anim groups...')
    #         self.anim_grp = self._create_group('anim')
    #         pm.parent(self.anim_grp, self.root.get_anims()[-1])


    def create_control_attributes(self):
        """
        Create eye radius and locator size control attributes on eye_loc
        """
        raise DeprecationWarning(
            'Please use EyeCoreLimbInit.create_control_attributes() '
            'method from now on.')
        # self.add_attribute(SeparatorAttr('eye_controls'))
        # eye_radius_model_attribute = Ae.EYE_RADIUS
        # eye_radius_model_attribute.dv = self.radius
        # eye_radius_attr = self.add_attribute(eye_radius_model_attribute)
        # self._check_eye_radius_attr(eye_radius_attr)
        # pm.connectAttr(self.radius_attr, self.eye_radius_attr)
        # self.add_attribute(Ae.LOC_SIZE)

    def _create_render_msh(self):
        self.msh, bs_node = add_output_blendshape(self.system_msh)
        pm.rename(self.msh, self._get_name(MayaShapes.MESH, self.name))
        pm.parent(self.msh, self.msh_grp, r=True)

    def _assign_shader(self):
        shader_name = f'{self.name}_lambert'
        if not pm.objExists(shader_name):
            shader_color = self.colors.get(self.name)
            self.shader = assign_lambert(
                self.msh, shader_name, use_existing=True)
            self.shader.color.set(shader_color)
            return True
        else:
            self.shader = assign_lambert(
                self.msh, shader_name, use_existing=True)
        return False

    @unlock_model
    def _report_pymel_limb_attributes(self):
        """
        Use report_attribute function to duplicate keyable user defined
        attributes from PymelLimb to aim_anim controller and connect them the
        other way around so that aim_anim will be the new entry point for
        value modification of these attributes.
        """
        attrs = [_.attrName()
                 for _ in self.model.listAttr(ud=True, keyable=True)
                 if _.type() != 'string' and _.attrName() != 'model_loc']
        report_attributes(self.model, self.aim_anim, attrs)

    def _create_uv_msh_grp(self):
        try:
            self.uv_msh_grp = self._create_group('uv_msh')
        except NameError:
            raise EditUvAlreadyActiveError('uv_msh_grp already exists')
        pm.parent(self.uv_msh_grp, self.system_grp)

    def _set_edit_uvs_visibility(self):
        pm.showHidden(self.uv_msh_grp, a=True)
        pm.hide(self.msh_grp)

    def _restore_visibility(self):
        LOGGER.debug(f'self.global_setup_grp: {self.global_system_grp}')
        pm.hide(self.global_system_grp)
        LOGGER.debug(f'self.msh_grp: {self.msh_grp}')
        pm.showHidden(self.msh_grp, a=True)

    def create_rig(self):
        raise DeprecationWarning('use the EyeCoreRigBuilder.build() method.')
        # LOGGER.debug(f'Creating rig base on self.model: {self.model}')
        # self._add_skin_system()
        # self._add_aim_system()

    def select(self):
        pm.select(self.model, replace=True)

    def edit_uvs(self):
        try:
            self._create_uv_msh_grp()
            self._set_edit_uvs_visibility()
        except EditUvAlreadyActiveError:
            self._set_edit_uvs_visibility()

    def update_uvs(self):
        self._restore_visibility()

    def delete_uv_msh(self):
        LOGGER.debug(f'Deleting self.uv_msh_grp \'{self.uv_msh_grp}\'...')
        pm.delete(self.uv_msh_grp)
        self.uv_msh_grp = ''

    def create(self):
        pass

    def build(self):
        pass

    def delete_mod(self):
        pm.delete(self.msh)