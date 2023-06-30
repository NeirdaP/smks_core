import pymel.core as pm
import smks_core.utils.maya.attributes.add

from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.rigging.smart_create import get_matrix_from_position

from smks_core.utils.maya import shaders
from smks_core.utils.maya import xforms
from smks_core.utils.maya.attributes.duplicate import duplicate_attribute
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya.axes import AXES
from smks_core.utils.maya.attributes import report_attributes
from smks_core.utils.maya.attributes.add import add_attr
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.utils.maya.xforms import get_lines_intersection_point, \
    get_distance_between_items

from smks_core.rigging import axes
from smks_core.rigging import blendshape_tools
from smks_core.rigging.elements import RigElements
from smks_core.utils.python.math_tools import get_distance_between_positions
from .eye_abstract_builder import EyeAbstractBuilder

from .eye_builder_exceptions import EditUvAlreadyActiveError, MayaNodeTypeError
from smks_core.rigging.pymonk.limbs.pymel_limbs.pymel_limb_decorators import unlock_pymel_limb
from smks_core.rigging.pymonk.limbs.pymel_limbs.pymel_limb_exceptions import NodeOperationError


class Core(EyeAbstractBuilder):

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, pymel_limb, limb_settings, global_builder):
        super(Core, self).__init__(pymel_limb, limb_settings)
        self._limb_settings = limb_settings

        self.radius = self.pymel_limb.radius.get()
        self.definition = self.pymel_limb.definition.get()
        self.center_item = None

        # get width axis that is different from aim_vector and up_vector
        self.width_axis_name = [axis for axis in AXES if axis not in (
            self.aim_vector_name, self.up_vector_name)][0]

        self._system_msh = None
        self._global_builder = global_builder

        self._eye_ray_length = None

    @property
    def global_builder(self):
        return self._global_builder

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    # Attributes
    @property
    def loc_size_attr(self): return self.pymel_limb.loc_size

    @property
    def eye_radius_attr(self): return self.pymel_limb.eye_radius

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
    def guide_joints(self):
        return self.pymel_limb.get_guide_joints()

    @property
    def guide_joint(self):
        return self.guide_joints[0]

    @property
    def eye_ray_length(self):
        return self._eye_ray_length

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

    def _create_msh_system_groups(self):
        self.system_grp = self._create_group('system')
        self.build_grp = self._create_group('build')
        self.build_crv_grp = self._create_group('build_crv')
        self.build_surf_grp = self._create_group('build_surf')
        self.revolve_build_crv_grp = self._create_group('revolve_build_crv')
        self.loft_build_crv_grp = self._create_group('loft_build_crv')
        self.revolved_surf_grp = self._create_group('revolved_surf')
        self.lofted_surf_grp = self._create_group('lofted_surf')
        self.msh_grp = self._create_group('msh')
        self.system_msh_grp = self._create_group('system_msh')
        self.anim_offset_grp = self._create_group('anim_offset')

    def _parent_msh_system_groups(self):
        pm.parent(self.build_grp, self.system_grp)
        pm.parent(self.build_crv_grp, self.build_grp)
        pm.parent(self.build_surf_grp, self.build_grp)
        pm.parent(self.revolve_build_crv_grp, self.build_crv_grp)
        pm.parent(self.loft_build_crv_grp, self.build_crv_grp)
        pm.parent(self.revolved_surf_grp, self.build_surf_grp)
        pm.parent(self.lofted_surf_grp, self.build_surf_grp)
        pm.parent(self.system_msh_grp, self.system_grp)
        pm.parent(self.anim_offset_grp, self.system_grp)

        # Parent to global groups
        pm.parent(self.system_grp, self.global_system_grp)
        pm.parent(self.msh_grp, self.global_msh_grp)

    def _set_groups_visibility(self):
        for _ in (self.system_grp, self.global_system_grp,):
            _.visibility.set(False)

    def _add_two_attributes(self, attribute1, attribute2, extra_part):
        """
        Create an addDoubleLinear node and connects the two given attributes as
        inputs, then returns the output result attribute.
        :param attribute1: first attribute to multiply
        :type attribute1: pm.Attribute
        :param attribute2: second attribute to multiply
        :type attribute2: pm.Attribute
        :param extra_part: name string to identify the node
        :type extra_part: str
        :return: addDoubleLinear output attribute
        :rtype: pm.Attribute
        """
        add = self._create_node('addDoubleLinear', extra_part)
        pm.connectAttr(attribute1, add.input1)
        pm.connectAttr(attribute2, add.input2)
        return add.output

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

    def create_control_attributes(self):
        """
        Create eye radius and locator size control attributes on eye_loc
        """
        self.pymel_limb.add_attr('separator', 'eye_controls')
        LOGGER.debug(f'self.radius: {self.radius}')
        eye_radius_attr = self.pymel_limb.add_attr('double', 'eye_radius',
                                                   min_value=0.01,
                                                   max_value=None,
                                                   dv=self.radius)
        if eye_radius_attr != self.pymel_limb.eye_radius:
            raise AttributeError(
                f'Expected {eye_radius_attr} as self.pymel_limbs.eye_radius, '
                f'got {self.pymel_limb.eye_radius}')
        pm.connectAttr(self.pymel_limb.radius, self.pymel_limb.eye_radius)
        self.pymel_limb.add_attr('double', 'loc_size', min_value=0.01,
                                                     max_value=None, dv=2)

    def _create_render_msh(self):
        self.msh, bs_node = blendshape_tools.add_output_blendshape(
            self.system_msh)
        pm.rename(self.msh, self._get_name(MayaShapes.MESH, self.name))
        LOGGER.debug(f'self.msh: {self.msh}')
        pm.parent(self.msh, self.msh_grp, r=True)

    def _assign_shader(self):
        shader_name = f'{self.name}_lambert'
        if not pm.objExists(shader_name):
            shader_color = self.colors.get(self.name)
            self.shader = shaders.assign_lambert(
                self.msh, shader_name, use_existing=True)
            self.shader.color.set(shader_color)
            return True
        else:
            self.shader = shaders.assign_lambert(
                self.msh, shader_name, use_existing=True)
        return False

    @unlock_pymel_limb
    def _report_pymel_limb_attributes(self):
        """
        Use report_attribute function to duplicate keyable user defined
        attributes from PymelLimb to aim_anim controller and connect them the
        other way around so that aim_anim will be the new entry point for
        value modification of these attributes.
        """
        LOGGER.debug(f'self.pymel_limbs: {self.pymel_limb}')
        attrs = [
            _.attrName() for _ in self.pymel_limb.listAttr(ud=True,
                                                           keyable=True)
            if _.type() != 'string' and _.attrName() != 'model_loc']

        LOGGER.debug('Copying attrs:')
        for attr in attrs:
            LOGGER.debug(f'{SPACE}- {attr}')
        report_attributes(self.pymel_limb, self.aim_anim, attrs)

    def calculate_eye_ray_length(self):
        eyes_anim = self._get_first_anim_parent()

        kwargs = {'q': True, 'ws': True, 't': True}
        eye_center = pm.xform(self.pymel_limb, **kwargs)
        eyes_center = pm.xform(eyes_anim, **kwargs)
        eye_tip = pm.xform(self.tip_guide, **kwargs)
        eyes_x_offset = [origin + offset for origin, offset
                         in zip(eyes_center, [1, 0, 0])]
        intersection = get_lines_intersection_point(eye_center, eye_tip,
                                                    eyes_center, eyes_x_offset)
        self._eye_ray_length = get_distance_between_positions(eye_center,
                                                              intersection)
        print(f"intersection: {intersection}")

    def _create_aim_anim(self):
        shape_scale = [self.radius, ] * 3
        self.aim_anim = self._create_anim('aim',
                                          shape_preset=ShapePresets.SQUARE,
                                          scale=shape_scale,
                                          shape_direction=self.aim_vector)
        set_color(self.aim_anim, self.color)
        LOGGER.debug(f'self.aim_anim: {self.aim_anim}')

        self.aim_anim_null = self._create_null('aim_anim')
        self.anim_null = self._create_null('anim')
        pm.parent(self.aim_anim, self.aim_anim_null)
        pm.parent(self.aim_anim_null, self.anim_null)
        parent = self._get_first_anim_parent()
        pm.parent(self.anim_null, parent)

        self.guide_joint_matrix = pm.xform(self.guide_joint, ws=True, m=True,
                                           q=True)

        pm.xform(self.anim_null, ws=True, m=self.guide_joint_matrix)
        LOGGER.debug(f'self.aim_anim: {self.aim_anim}')

        self.calculate_eye_ray_length()

        # Place aim_anim_null
        self.aim_anim_null.translate.set([axis * self.eye_ray_length
                                          for axis in self.aim_vector])

    def _create_aim_anim_loc(self):
        """
        Create an aim_anim_loc system to track inherited transformations from
        the eyes_anim controller added to the aim_anim_loc
        """
        eyes_anim = self._get_first_anim_parent()
        eyes_anim_null = eyes_anim.getParent()
        self.aim_anim_loc_null = self._create_null('aim_anim_loc',
                                                   parent=eyes_anim_null)
        self.aim_anim_loc = self._create_locator('aim_anim',
                                                 parent=self.aim_anim_loc_null)

        matrix = pm.xform(self.aim_anim, q=True, ws=True, matrix=True)
        pm.xform(self.aim_anim_loc_null, ws=True, m=matrix)

        LOGGER.debug(f'self.aim_anim_loc_null: {self.aim_anim_loc_null}')
        LOGGER.debug(f'self.aim_anim_loc: {self.aim_anim_loc}')

        pm.parentConstraint(self.aim_anim, self.aim_anim_loc)

    def _create_skin_system_grp(self):
        self.skin_system_grp = self._create_group('skin_system')
        pm.parent(self.skin_system_grp, self.system_grp)

    def _create_skin_jnt(self):
        self.eye_skin = self._create_node(RigElements.SKIN_JOINT, 'eye')
        pm.parent(self.eye_skin, self.skin_system_grp)

    def _create_aim_system_grp(self):
        self.aim_system_grp = self._create_group('aim_system')
        pm.parent(self.aim_system_grp, self.system_grp)

    def _create_uv_msh_grp(self):
        try:
            self.uv_msh_grp = self._create_group('uv_msh')
        except NameError:
            raise EditUvAlreadyActiveError('uv_msh_grp already exists')
        pm.parent(self.uv_msh_grp, self.system_grp)

    def _create_aim_loc(self):
        self.aim_loc = self._create_locator('eye_aim')
        LOGGER.debug(f'self.aim_loc: {self.aim_loc}')

        offset = (0, ) * 3
        LOGGER.debug('self.pymel_limbs: {}'.format(self.pymel_limb))

        self.aim_loc_null = self._create_null('aim_loc')

        pm.parent(self.aim_loc, self.aim_loc_null)
        pm.parent(self.aim_loc_null, self.aim_system_grp)

        old_offset = [a + b * self.radius for a, b in zip(offset, self.aim_vector)]
        LOGGER.info(f'Comparing old offset: {old_offset}')

        LOGGER.info(f'Multiplying self.eye_ray_length with self.aim_vector '
                    f'components...')
        LOGGER.info(f'self.eye_ray_length: {self.eye_ray_length}')
        LOGGER.info(f'self.aim_vector: {self.aim_vector}')
        offset = [_ * self.eye_ray_length for _ in self.aim_vector]
        LOGGER.info(f'Comparing new offset: {offset}')

        pm.move(*offset, self.aim_loc_null, objectSpace=True, relative=True)
        pm.connectAttr(self.aim_anim_loc.t, self.aim_loc.t)
        pm.connectAttr(self.aim_anim_null.t, self.aim_loc_null.t)

    def _create_up_loc(self):
        self.up_loc = self._create_locator('eye_up')
        LOGGER.debug(f'self.up_loc: {self.up_loc}')

        pm.parent(self.up_loc, self.aim_system_grp)

        offset = (0, ) * 3
        LOGGER.debug(f'self.pymel_limbs: {self.pymel_limb}')
        up_axis = axes.get_closest_axis(
            self.pymel_limb, ignore_axis=self.aim_vector,
            target_world_axis=self.up_vector)
        LOGGER.debug(f'up_axis: {up_axis}')

        offset = [a + b * self.radius for a, b in zip(offset, up_axis)]
        pm.move(*offset, self.up_loc, objectSpace=True, relative=True)

    def _connect_aim_system(self):
        LOGGER.debug(f'self.aim_loc: {self.aim_loc}')
        LOGGER.debug(f'self.eye_skin: {self.eye_skin}')
        LOGGER.debug(
            f"pm.aimConstraint('{self.aim_loc}', '{self.eye_skin}', "
            f"aimVector={self.aim_vector}, upVector={self.up_vector}, "
            f"worldUpType='object', worldUpObject='{self.up_loc}')")
        pm.aimConstraint(
            self.aim_loc, self.eye_skin,
            aimVector=self.aim_vector,
            upVector=self.up_vector,
            worldUpType='object',
            worldUpObject=self.up_loc)

    def _add_skin_system(self):
        self._create_skin_system_grp()
        self._create_skin_jnt()

    def _add_aim_system(self):
        self._create_aim_anim()
        self._create_aim_anim_loc()
        self._create_aim_system_grp()
        self._create_aim_loc()
        self._create_up_loc()
        self._connect_aim_system()

    def _create_ffd_system(self):
        self.ffd_system_grp = self._create_group('ffd_system')
        self.ffd_null = self._create_null('ffd')
        pm.select(clear=True)
        name = self.naming_convention.get_name(self.limb_name, 'lattice',
                                               side=self.side_name)
        lattice_nodes = pm.lattice(divisions=(3, ) * 3, ldivisions=(3, ) * 3,
                                   name=name)
        LOGGER.debug(f'lattice_nodes: {lattice_nodes}')
        ffd = lattice_nodes[0]
        LOGGER.debug(f'ffd: {ffd}')
        ffd.outsideLattice.set(1)  # set to all

        self.ffd = lattice_nodes[0]
        LOGGER.debug('self.ffd: {}'.format(self.ffd))
        self.lattice = lattice_nodes[1]
        self.lattice_base = lattice_nodes[2]
        LOGGER.debug(f'self.lattice: {self.lattice}')
        LOGGER.debug(f'self.lattice_base: {self.lattice_base}')
        pm.parent(self.lattice, self.ffd_null)
        pm.parent(self.lattice_base, self.ffd_null)
        pm.parent(self.ffd_null, self.ffd_system_grp)
        pm.parent(self.ffd_system_grp, self.system_grp)

        pm.xform(self.ffd_null, matrix=pm.xform(
            self.guide_joint, q=True, ws=True, matrix=True))
        self.ffd_null.s.set((self.radius * 2, ) * 3)

        self._add_geometries_to_skin_set((self.lattice, ))

    def _set_edit_uvs_visibility(self):
        pm.showHidden(self.uv_msh_grp, a=True)
        pm.hide(self.msh_grp)

    def _restore_visibility(self):
        LOGGER.debug(f'self.global_setup_grp: {self.global_system_grp}')
        pm.hide(self.global_system_grp)
        LOGGER.debug(f'self.msh_grp: {self.msh_grp}')
        pm.showHidden(self.msh_grp, a=True)

    def _connect_attributes(self):
        """
        Connect control attributes
        """
        mdl = self._create_node('multDoubleLinear', 'guide_size')
        pm.connectAttr(self.pymel_limb.eye_radius, f'{mdl}.i1')
        pm.connectAttr(self.loc_size_attr, f'{mdl}.i2')

        for axis in 'XYZ':
            for shape in self.pymel_limb.getShapes(type='locator'):
                pm.connectAttr(f'{mdl}.o', f'{shape}.localScale{axis}')

    def initialize_eye_loc_hierarchy(self):
        LOGGER.debug(f'self.side_name: {self.side_name}')
        # if self.system_grp:
        #     raise ExistingModError(f'{self.pymel_limbs} already has a built '
        #                            f'Mod system.')

        self._create_msh_system_groups()
        self._parent_msh_system_groups()
        self._set_groups_visibility()
        LOGGER.debug(f'self.side_name: {self.side_name}')
        xforms.matrix_constraint(self.guide_joint, self.msh_grp, mo=False)

    def create_msh(self):
        if not self.pymel_limb:
            raise RuntimeError(f'Expected an eye_loc, got: {self.pymel_limb}.')
        self._connect_attributes()

    def create_rig(self):
        LOGGER.debug(f'Creating rig base on self.pymel_limbs: {self.pymel_limb}')
        self._add_skin_system()
        self._add_aim_system()

    def add_ffd(self):
        self._create_ffd_system()

    def select(self):
        pm.select(self.pymel_limb, replace=True)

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

    def delete(self):
        pass
