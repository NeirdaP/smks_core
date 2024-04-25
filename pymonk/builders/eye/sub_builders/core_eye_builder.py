import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.maya.attributes.duplicate import duplicate_attribute
from smks_core.maya.attributes.report import report_attributes

from smks_core.maya.axes import AXES

from smks_core.maya.rigging.blendshape_tools import add_output_blendshape

from smks_core.maya.shaders import assign_lambert
from smks_core.maya.shapes import MayaShapes

from smks_core.maya.xforms import (matrix_constraint, )

from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import (
    SeparatorAttr)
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

    @property
    def eye_radius_attr(self):
        return self.get_attribute(Ae.EYE_RADIUS)

    @property
    def eye_radius(self):
        return self.get_attribute_value(Ae.EYE_RADIUS)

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




    def _get_dv(self, operation):
        if operation.startswith('+'):
            return 0
        elif operation.startswith('*'):
            factor = self._get_operation_value(operation)
            if factor:
                return 1/factor
            return 1
        else:
            raise NodeOperationError(f'Expected + or * as an operator, got '
                                     f'{operation[0]}')

    @staticmethod
    def _get_has_min_value(operation):
        if operation.startswith('+'):
            return False
        elif operation.startswith('*'):
            return True
        else:
            raise NodeOperationError(f'Expected + or * as an operator, got '
                                     f'{operation[0]}')

    def _add_clone_attrs(self, pymel_limb_attr, operation='+'):
        """
        Duplicate given pymel_limb_attr both onto self.anim_offset_grp and
        self.system_grp.
        original pymel_limb_attr and anim_offset_attr's values are then
        connected to an addDoubleLinear node to sum up their values and then
        connected into the system_grp_attr
        :param pymel_limb_attr: PymelLimb attribute to clone and connect.
        :type pymel_limb_attr: pm.Attribute
        :param operation: add or mult depending on the desired operation.
        :type operation: str
        :return: system_grp_attr
        :rtype: pm.Attribute
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt(1)}pymel_limb_attr: {pymel_limb_attr}')
        ln = pymel_limb_attr.attrName()

        dv = self._get_dv(operation)
        kwargs_override = {'hasMinValue': self._get_has_min_value(operation),
                           'hasMaxValue': False, 'dv': dv}

        anim_offset_attr = duplicate_attribute(pymel_limb_attr,
                                               self.anim_offset_grp, prefix='',
                                               kwargs_override=kwargs_override)
        anim_offset_attr.set(dv)
        system_grp_attr = duplicate_attribute(pymel_limb_attr, self.system_grp,
                                              prefix='')
        LOGGER.info(f'{ind.nt(1)}anim_offset_attr: {anim_offset_attr}')
        LOGGER.info(f'{ind.nt(1)}system_grp_attr: {system_grp_attr}')

        output_attr = self._operate_two_attributes(pymel_limb_attr,
                                                   anim_offset_attr, ln,
                                                   operation=operation)
        pm.connectAttr(output_attr, system_grp_attr)
        return system_grp_attr

    def _check_eye_radius_attr(self, eye_radius_attr):
        """
        TODO - Remove later
        :param eye_radius_attr:
        :return:
        """
        if eye_radius_attr != self.eye_radius_attr:
            raise AttributeError(
                f'Expected {eye_radius_attr} as self.pymel_limbs.eye_radius, '
                f'got {self.eye_radius}')

    def create_control_attributes(self):
        """
        Create eye radius and locator size control attributes on eye_loc
        """
        self.add_attribute(SeparatorAttr('eye_controls'))
        eye_radius_model_attribute = Ae.EYE_RADIUS
        eye_radius_model_attribute.dv = self.radius
        eye_radius_attr = self.add_attribute(eye_radius_model_attribute)
        self._check_eye_radius_attr(eye_radius_attr)
        pm.connectAttr(self.radius_attr, self.eye_radius_attr)
        self.add_attribute(Ae.LOC_SIZE)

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