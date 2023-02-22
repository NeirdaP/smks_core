import pymel.core as pm

from smks_core.logging import LOGGER, SPACE

from smks_core.utils.maya import shaders
from smks_core.utils.maya import xforms
from smks_core.utils.maya.attributes import add_attr, report_attributes
from smks_core.utils.maya.axes import get_axis_from_vector

from smks_core.rigging import axes
from smks_core.rigging import blendshape_tools
from smks_core.rigging.elements import RigElements

from .eye_builder_exceptions import EditUvAlreadyActiveError

from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property
from smks_core.rigging.pymonk.maya_limb.builders.base_builder import BaseBuilder


class Core(BaseBuilder):

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, pymel_limb, limb_settings):
        super(Core, self).__init__(pymel_limb, limb_settings)
        # self._eye_builder = eye_builder
        self._limb_settings = limb_settings

        self.radius = self.pymel_limb.radius.get()
        # self.side_name = limb_settings.side_name
        # self.primary_axis = limb_settings.direction
        # self.secondary_axis = limb_settings.up_direction
        self.definition = self.pymel_limb.definition.get()
        # self.center_item = self.pymel_limb.center_item.get()
        self.center_item = None
        # self.val_data = controller.val_data()
        # self.safe_val_data = controller.safe_val_data()
        # self.type_data = controller.type_data()
        # self.selected_side = eye_builder.selected_side
        # self.naming_convention = eye_builder.naming_convention

        # self.abs_primary_axis = [abs(_) for _ in self.primary_axis]

        self._system_msh = None
        # self.val_data_attr = None
        # self.type_data_attr = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |

    # @property
    # def eye_builder(self):
    #     return self._eye_builder

    @property
    def name(self):
        return self.__class__.__name__.lower()

    # @property
    # def color(self):
    #     return self.eye_builder.get_color(self.name)

    @property
    def primary_axis_name(self):
        return get_axis_from_vector(self.primary_axis)

    @property
    def abs_primary_axis_name(self):
        return get_axis_from_vector(self.abs_primary_axis)

    # Attributes
    @property
    def loc_size_attr(self): return self.pymel_limb.loc_size

    @property
    def eye_radius_attr(self): return self.pymel_limb.eye_radius

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___
    # root = item_root_limb_property('root', None)
    # root = ctrl_property('root', '')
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
    build_grp = item_limb_property('build_grp', None)
    build_crv_grp = item_limb_property('build_crv_grp', None)
    build_surf_grp = item_limb_property('build_surf_grp', None)
    lofted_surf_grp = item_limb_property('lofted_surf_grp', None)
    uv_msh_grp = item_limb_property('uv_msh_grp', None)

    # rigging nodes
    eye_skin = item_limb_property('eye_skin', None)
    ffd = item_limb_property('ffd', None)

    @property
    def system_msh(self):
        return self._system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self._system_msh = system_msh

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_anim_grp(self):
        try:
            return self.anim_grp
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))
            LOGGER.info('Creating anim groups...')
            self.global_anim_grp = self._create_global_group('anim')
            self.anim_grp = self._create_group('anim')
            pm.parent(self.anim_grp, self.global_anim_grp)
            pm.parent(self.global_anim_grp, self.root)

    def _create_skin_grp(self):
        if not self.skin_grp:
            self.skin_grp = self._create_group('skin')
            pm.parent(self.skin_grp, self._grp)
        return self.skin_grp

    # def _get_name(self, *args, **kwargs):
    #     # LOGGER.debug('self.eye_builder {}'.format(self.eye_builder))
    #     return self.naming_convention.get_name(*args, **kwargs)

    def _create_node(self, name, node_type):
        node_name = self._get_name(name, node_type, self.side_name)
        if pm.objExists(node_name):
            py_node = pm.PyNode(node_name)
            raise NameError(
                'A node named {} and of type {} already exists'.format(
                    py_node, py_node.type()))
        node = pm.createNode(node_type, n=node_name)

        LOGGER.debug('node: {}'.format(node))
        return node

    def _create_global_group(self, name, extra_part=None):
        group_name = self._get_name(name, 'group', extra_part=extra_part)
        try:
            group = pm.PyNode(group_name)
        except pm.MayaNodeError:
            group = pm.createNode('transform', n=group_name)
        except Exception:
            raise
        LOGGER.debug('global_group: {}'.format(group))
        return group

    def _create_group(self, name, extra_part=None):
        node_name = self._get_name(
            'eye_{}'.format(name), 'group', extra_part=extra_part)
        if pm.objExists(node_name):
            py_node = pm.PyNode(node_name)
            raise NameError(
                'A node named {} and of type {} already exists'.format(
                    py_node, py_node.type()))
        node = pm.createNode('transform', n=node_name)
        LOGGER.debug('group: {}'.format(node))
        return node

    def _create_null(self, name):
        node = pm.createNode(
            RigElements.transform_type(RigElements.NULL),
            n=self._get_name(
                'eye_{}'.format(name), RigElements.NULL, self.side_name))
        LOGGER.debug('null: {}'.format(node))
        return node

    def _create_msh_system_grps(self):

        # Global groups (unique for all limbs)
        try:
            pm.objExists(self.global_setup_grp)
        except pm.MayaAttributeError:
            self.global_setup_grp = self._create_global_group('setup')
        LOGGER.info('self.global_setup_grp: {}'.format(self.global_setup_grp))

        try:
            pm.objExists(self.global_msh_grp)
        except pm.MayaAttributeError:
            self.global_msh_grp = self._create_global_group('msh')
        LOGGER.info('self.global_msh_grp: {}'.format(self.global_msh_grp))

        try:
            pm.objExists(self.global_root_grp)
        except pm.MayaAttributeError:
            self.global_root_grp = self._create_global_group('root')
        LOGGER.info('self.global_root_grp: {}'.format(self.global_root_grp))

        # groups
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

        pm.parent(self.global_msh_grp, self.global_root_grp)
        pm.parent(self.global_setup_grp, self.global_root_grp)
        pm.parent(self.system_grp, self.global_setup_grp)

        pm.parent(self.build_grp, self.system_grp)
        pm.parent(self.build_crv_grp, self.build_grp)
        pm.parent(self.build_surf_grp, self.build_grp)
        pm.parent(self.revolve_build_crv_grp, self.build_crv_grp)
        pm.parent(self.loft_build_crv_grp, self.build_crv_grp)
        pm.parent(self.revolved_surf_grp, self.build_surf_grp)
        pm.parent(self.lofted_surf_grp, self.build_surf_grp)
        pm.parent(self.msh_grp, self.global_msh_grp)
        pm.parent(self.system_msh_grp, self.system_grp)

        if not self.lofted_surf_grp:
            raise RuntimeError('self.lofted_surf_grp not found: {}'.format(
                self.lofted_surf_grp))

        for _ in (self.global_setup_grp, ):
            _.visibility.set(False)

    # def _get_val_data_attr(self, attr_name=PymonkEnum.EYE_LOC_VAL_ATTR):
    #     if not self.pymel_limb:
    #         raise RuntimeError('No eye_loc could be found.')
    #     val_data_attr_name = '{}.{}'.format(self.pymel_limb, attr_name)
    #     LOGGER.debug('Checking if val_data_attr_name ({}) exists...'.format(
    #         val_data_attr_name))
    #     if not pm.objExists(val_data_attr_name):
    #         LOGGER.debug('{}It does not: Creating it...'.format(SPACE))
    #         self.val_data_attr = add_attr(
    #             item=self.pymel_limb, attr_type='string', ln=attr_name, dv='')
    #     else:
    #         if not self.val_data_attr:
    #             self.val_data_attr = pm.Attribute(val_data_attr_name)

    #     LOGGER.debug('{}self.val_data_attr: {}'.format(
    #         SPACE, self.val_data_attr))
    #     return self.val_data_attr

    # def _create_rig_system_grps(self):
    #     """
    #     Create all groups required during create_rig procedure that are not
    #     necessary when creating limb or eye meshes
    #     """
    #     self.global_root_grp = self._create_global_group('root_grp')
    #     LOGGER.info('self.global_root_grp: {}'.format(self.global_root_grp))
    #     raise RuntimeError('root')

    # def _get_type_data_attr(self, attr_name=PymonkEnum.EYE_LOC_TYPE_ATTR):
    #     if not self.pymel_limb:
    #         raise RuntimeError('No eye_loc could be found.')
    #     type_data_attr_name = '{}.{}'.format(self.pymel_limb, attr_name)
    #     LOGGER.debug('Checking if type_data_attr_name ({}) exists...'.format(
    #         type_data_attr_name))
    #     if not pm.objExists(type_data_attr_name):
    #         LOGGER.debug('{}It does not: Creating it...'.format(SPACE))
    #         self.type_data_attr = add_attr(
    #             item=self.pymel_limb, attr_type='string', ln=attr_name, dv='')
    #     else:
    #         if not self.type_data_attr:
    #             self.type_data_attr = pm.Attribute(type_data_attr_name)
    #
    #     LOGGER.debug('{}self.type_data_attr: {}'.format(
    #         SPACE, self.type_data_attr))
    #     return self.type_data_attr

    def _create_control_attribute(self):
        """
        Create eye radius and locator size control attributes on eye_loc
        """
        add_attr(self.pymel_limb, 'separator', 'eye_controls')
        LOGGER.debug('self.radius: {}'.format(self.radius))
        eye_radius_attr = add_attr(
            self.pymel_limb, 'double', 'eye_radius',
            min_value=0.01, max_value=None, dv=self.radius)
        if eye_radius_attr != self.pymel_limb.eye_radius:
            raise AttributeError(
                'Expected {} as self.pymel_limb.eye_radius, got {}'.format(
                    eye_radius_attr, self.pymel_limb.eye_radius))

        loc_size_attr = add_attr(
            self.pymel_limb, 'double', 'loc_size',
            min_value=0.01, max_value=None, dv=2)

    def _create_render_msh(self):
        self.msh, bs_node = blendshape_tools.add_output_blendshape(
            self.system_msh)
        self.msh = pm.rename(
            self.msh, self._get_name(self.name, 'mesh', self.side_name))
        LOGGER.debug('self.msh: {}'.format(self.msh))
        pm.parent(self.msh, self.msh_grp, r=True)

    def _assign_shader(self):
        shader_name = '{}_lambert'.format(self.name)
        if not pm.objExists(shader_name):
            self.shader = shaders.assign_lambert(
                self.msh, shader_name, use_existing=True)
            self.shader.color.set(self.color)
            return True
        else:
            self.shader = shaders.assign_lambert(
                self.msh, shader_name, use_existing=True)
        return False

    def _create_aim_anim(self):
        LOGGER.debug('_create_aim_anim: {}'.format(self._create_aim_anim))
        self._create_anim_grp()

        self.aim_anim, self.aim_anim_node = pm.circle(
            normal=self.primary_axis, n=self._get_name(
                'eye_aim', RigElements.CONTROLLER, self.side_name))

        self.aim_anim_null = self._create_null('aim_anim')
        self.anim_null = self._create_null('anim')
        pm.parent(self.aim_anim, self.aim_anim_null)
        pm.parent(self.aim_anim_null, self.anim_null)
        pm.parent(self.anim_null, self.anim_grp)

        pm.xform(self.anim_null, ws=True, m=pm.xform(
            self.pymel_limb, ws=True, m=True, q=True))

        # self._connect_control_attribute()
        LOGGER.debug('self.pymel_limb: {}'.format(self.pymel_limb))
        attrs = [
            _.attrName() for _ in self.pymel_limb.listAttr(ud=True,
                                                           keyable=True)
            if _.type() != 'string' and _.attrName() != 'model_loc']

        LOGGER.debug('Copying attrs:')
        for attr in attrs:
            LOGGER.debug('{}- {}'.format(SPACE, attr))

        LOGGER.info('self.aim_anim: {}'.format(self.aim_anim))
        report_attributes(self.pymel_limb, self.aim_anim, attrs)

        # Place aim_anim_null
        self.aim_anim_null.translate.set(
            [axis * 4 * self.radius for axis in self.primary_axis])

    def _create_skin_system_grp(self):
        self.skin_system_grp = self._create_group('skin_system')
        LOGGER.info('self.global_setup_grp: {}'.format(self.global_setup_grp))
        pm.parent(self.skin_system_grp, self.global_setup_grp)

    def _create_skin_jnt(self):
        self.eye_skin = pm.createNode('joint', n=self._get_name(
            'eye', 'skin_joint', self.side_name))
        pm.parent(self.eye_skin, self.skin_system_grp)

    def _bind_skin(self):
        pm.skinCluster(
            self.eye_skin, self.system_msh, maximumInfluences=1,
            obeyMaxInfluences=True)

    def _create_aim_system_grp(self):
        self.aim_system_grp = self._create_group('aim_system')
        pm.parent(self.aim_system_grp, self.global_setup_grp)

    def _create_uv_msh_grp(self):
        try:
            self.uv_msh_grp = self._create_group('uv_msh')
        except NameError:
            raise EditUvAlreadyActiveError('uv_msh_grp already exists')
        pm.parent(self.uv_msh_grp, self.global_setup_grp)

    def _create_aim_loc(self):
        self.aim_loc = pm.spaceLocator(
            name=self._get_name('eye_aim', 'locator', self.side_name))
        LOGGER.debug('self.aim_loc: {}'.format(self.aim_loc))

        offset = (0, ) * 3
        LOGGER.debug('self.pymel_limb: {}'.format(self.pymel_limb))

        self.aim_loc_null = self._create_null('aim_loc')

        pm.parent(self.aim_loc, self.aim_loc_null)
        pm.parent(self.aim_loc_null, self.aim_system_grp)

        offset = [
            a + b * self.radius for a, b in zip(offset, self.primary_axis)]

        pm.move(
            offset[0], offset[1], offset[2],
            self.aim_loc_null, objectSpace=True, relative=True)
        pm.connectAttr(self.aim_anim.t, self.aim_loc.t)
        pm.connectAttr(self.aim_anim_null.t, self.aim_loc_null.t)

    def _create_up_loc(self):
        self.up_loc = pm.spaceLocator(
            name=self._get_name('eye_up', 'locator', self.side_name))
        LOGGER.debug('self.up_loc: {}'.format(self.up_loc))

        pm.parent(self.up_loc, self.aim_system_grp)

        offset = (0, ) * 3
        LOGGER.debug('self.pymel_limb: {}'.format(self.pymel_limb))
        up_axis = axes.get_closest_axis(
            self.pymel_limb, ignore_axis=self.primary_axis,
            target_world_axis=self.secondary_axis)
        LOGGER.debug('up_axis: {}'.format(up_axis))

        offset = [a + b * self.radius for a, b in zip(offset, up_axis)]
        pm.move(
            offset[0], offset[1], offset[2],
            self.up_loc, objectSpace=True, relative=True)

    def _connect_aim_system(self):
        LOGGER.debug('self.aim_loc: {}'.format(self.aim_loc))
        LOGGER.debug('self.eye_skin: {}'.format(self.eye_skin))
        LOGGER.debug(
            "pm.aimConstraint('{}', '{}', aimVector={}, upVector={}, "
            "worldUpType='object', worldUpObject='{}')".format(
                self.aim_loc,
                self.eye_skin,
                self.primary_axis,
                self.secondary_axis,
                self.up_loc))
        pm.aimConstraint(
            self.aim_loc, self.eye_skin,
            aimVector=self.primary_axis,
            upVector=self.secondary_axis,
            worldUpType='object',
            worldUpObject=self.up_loc)

    def _add_skin_system(self):
        self._create_skin_system_grp()
        self._create_skin_jnt()

    def _add_aim_system(self):
        self._create_aim_anim()
        self._create_aim_system_grp()
        self._create_aim_loc()
        self._create_up_loc()
        self._connect_aim_system()

    def _create_ffd_system(self):
        self.ffd_system_grp = self._create_group('ffd_system')
        self.ffd_null = self._create_null('ffd')
        pm.select(clear=True)
        lattice_nodes = pm.lattice(
            divisions=(3, ) * 3,
            ldivisions=(3, ) * 3,
        )
        LOGGER.info('lattice_nodes: {}'.format(lattice_nodes))
        ffd = lattice_nodes[0]
        LOGGER.info('ffd: {}'.format(ffd))

        import logging
        LOGGER.setLevel(logging.DEBUG)
        self.ffd = lattice_nodes[0]
        LOGGER.info('self.ffd: {}'.format(self.ffd))
        LOGGER.setLevel(logging.INFO)
        # raise RuntimeError('Stop')
        self.lattice = lattice_nodes[1]
        self.lattice_base = lattice_nodes[2]
        LOGGER.info('self.lattice: {}'.format(self.lattice))
        LOGGER.info('self.lattice_base: {}'.format(self.lattice_base))
        pm.parent(self.lattice, self.ffd_null)
        pm.parent(self.lattice_base, self.ffd_null)
        pm.parent(self.ffd_null, self.ffd_system_grp)
        pm.parent(self.ffd_system_grp, self.global_setup_grp)

        pm.xform(self.ffd_null, matrix=pm.xform(
            self.pymel_limb, q=True, ws=True, matrix=True))
        self.ffd_null.s.set((self.radius * 2, ) * 3)

    def _assign_ffd(self):
        LOGGER.info('self.ffd: {}'.format(self.ffd))
        LOGGER.info('self.msh: {}'.format(self.msh))
        pm.lattice(self.ffd, e=True, g=self.msh)

    def _set_edit_uvs_visibility(self):
        pm.showHidden(self.uv_msh_grp, a=True)
        pm.hide(self.msh_grp)

    def _restore_visibility(self):
        LOGGER.debug('self.global_setup_grp: {}'.format(self.global_setup_grp))
        pm.hide(self.global_setup_grp)
        LOGGER.debug('self.msh_grp: {}'.format(self.msh_grp))
        pm.showHidden(self.msh_grp, a=True)

    def _connect_attributes(self):
        """
        Connect control attributes
        """
        mdl = pm.createNode("multDoubleLinear", n="eye_loc_size_mdl")
        pm.connectAttr(self.pymel_limb.eye_radius, '{}.i1'.format(mdl))
        pm.connectAttr(self.loc_size_attr, '{}.i2'.format(mdl))

        for axis in 'XYZ':
            for shape in self.pymel_limb.getShapes(type='locator'):
                pm.connectAttr(
                    '{}.o'.format(mdl),
                    '{}.localScale{}'.format(shape, axis))

    def _initialize_eye_rig(self):
        LOGGER.debug('self.pymel_limb: {}'.format(self.pymel_limb))
        pm.parent(self.pymel_limb, self.global_root_grp)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    # def create_eye_loc(self):
    #     """
    #     Create a new model_loc instance being the eye_loc
    #     eye_loc will hold every important node to remind in a couple of
    #     serialized dicts stored as Maya custom string attributes on the
    #     locator's transform
    #     :return: None
    #     """
    #     raise RuntimeError('Please initiate Eye instance instead.')
    #     # eye_loc_name = self.controller.get_eye_loc_name()
    #     # LOGGER.debug('eye_loc_name: {}'.format(eye_loc_name))
    #     #
    #     # # self.pymel_limb = model_loc.create_new_model_loc(eye_loc_name)
    #     self.pymel_limb = PymelLimbController.get_pymel_limb(eye_loc_name)
    #     #
    #     # add_attr(self.pymel_limb, 'short3', ln='primary_axis', dv=(0, 1, 0))
    #     # add_attr(self.pymel_limb, 'short3', ln='abs_primary_axis', dv=(0, 1, 0))
    #     # add_attr(self.pymel_limb, 'short3', ln='secondary_axis', dv=(0, 0, 1))
    #     # # add_attr(self.pymel_limb, 'short3', ln='radius', dv=(0, 0, 1))
    #     #
    #     # LOGGER.debug('{}Created new self.pymel_limb: {}'.format(
    #     #     SPACE, self.pymel_limb))

    def initialize_eye_loc_hierarchy(self):
        LOGGER.info('self.side_name: {}'.format(self.side_name))
        self._create_msh_system_grps()
        LOGGER.info('self.side_name: {}'.format(self.side_name))
        xforms.matrix_constraint(self.pymel_limb, self.msh_grp, mo=False)

    def create_msh(self):
        if not self.pymel_limb:
            raise RuntimeError('Expected an eye_loc, got: {}.'.format(
                self.pymel_limb))
        self._create_control_attribute()
        self._connect_attributes()

    def create_rig(self):
        LOGGER.debug('Creating rig base on self.pymel_limb: {}'.format(
            self.pymel_limb))
        # self._create_rig_system_grps()
        self._initialize_eye_rig()
        self._add_skin_system()
        self._add_aim_system()

    def add_ffd(self):
        self._create_ffd_system()

    def place_eye_loc(self):
        pm.xform(self.pymel_limb, ws=True, m=pm.xform(
            self.center_item, q=True, ws=True, m=True))

    # def store_model(self, model):
    #     """
    #     store model representation in self.pymel_limb_attr.
    #     :param safe_val_data: model safe value data (dict)
    #     :param type_data: model type data (dict)
    #     """
    #     LOGGER.debug('Storing model...')
    #     safe_val_data, type_data = model
    #     LOGGER.debug('{}safe_val_data:'.format(SPACE))
    #     # pprint.pprint(safe_val_data)
    #
    #     LOGGER.debug('{}type_data:'.format(SPACE))
    #     # pprint.pprint(type_data)
    #
    #     # self._get_val_data_attr()
    #     # self._get_type_data_attr()
    #
    #     pm.setAttr(self.val_data_attr, json.dumps(safe_val_data))
    #     pm.setAttr(self.type_data_attr, json.dumps(type_data))
    #
    #     return self.pymel_limb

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
        LOGGER.debug('Deleting self.uv_msh_grp \'{}\'...'.format(
            self.uv_msh_grp))
        pm.delete(self.uv_msh_grp)
        self.uv_msh_grp = ''
