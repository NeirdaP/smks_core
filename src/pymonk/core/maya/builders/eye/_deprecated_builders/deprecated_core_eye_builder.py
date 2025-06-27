import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.report import report_attributes

from smks_core.src.maya.rigging.blendshape_tools import add_output_blendshape

from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute

from smks_core.src.pymonk.core.maya.builders.eye import (
    DeprecatedEyeMayaBuilder)

from smks_core.src.pymonk.core.exceptions.builders import EditUvAlreadyActiveError
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_limb_model)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.src.pymonk.core.maya.limbs.attributes.root_limb_attributes import RootLimbAttribute


class DeprecatedCoreEyeBuilderDeprecated(DeprecatedEyeMayaBuilder):

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements = {LimbAttribute.SYSTEM_NODES,
                                 RootLimbAttribute.GLOBAL_GROUPS}
        self.center_item = None

        # get width axis that is different from aim_vector and up_vector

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

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___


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
        pm.rename(self.msh, self.get_name(MayaShapeType.MESH, self.name))
        pm.parent(self.msh, self.limb_msh_grp, r=True)

    @unlock_limb_model
    def _report_pymel_limb_attributes(self):
        """
        Use report_attribute function to duplicate keyable user defined
        attributes from PymelLimb to aim_anim controller and connect them the
        other way around so that aim_anim will be the new entry point for
        value modification of these attributes.
        """
        model = self.limb.model
        attrs = [_.attrName()
                 for _ in model.listAttr(ud=True, keyable=True)
                 if _.type() != 'string' and _.attrName() != 'model_loc']
        report_attributes(model, self.limb.aim_anim, attrs)

    def _create_uv_msh_grp(self):
        try:
            self.uv_msh_grp = self._create_group('uv_msh')
        except NameError:
            raise EditUvAlreadyActiveError('uv_msh_grp already exists')
        pm.parent(self.uv_msh_grp, self.limb_system_grp)

    def _set_edit_uvs_visibility(self):
        pm.showHidden(self.uv_msh_grp, a=True)
        pm.hide(self.limb_msh_grp)

    def _restore_visibility(self):
        LOGGER.debug(f'self.global_setup_grp: {self.root.system_grp}')
        pm.hide(self.root.system_grp)
        LOGGER.debug(f'self.msh_grp: {self.limb_msh_grp}')
        pm.showHidden(self.limb_msh_grp, a=True)

    def create_rig(self):
        raise DeprecationWarning('use the EyeCoreRigBuilder.build() method.')
        # LOGGER.debug(f'Creating rig base on self.models: {self.models}')
        # self._add_skin_system()
        # self._add_aim_system()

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
        self.limb.uv_msh_grp = ''

    def create(self):
        pass

    def build(self):
        pass
