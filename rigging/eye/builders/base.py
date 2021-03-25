import logging
# import pprint
import json
import pymel.core as pm
from smks_core.utils.maya import attributes, shaders, xforms
from smks_core.rigging import axes, blendshape_tools
from smks_core.rigging.eye import lib, tools as eye_tools
from smks_core.rigging import safe_duplicate

SPACE = ' ' * 4


class Base(object):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    radius = eye_tools.ctrl_property('radius')
    side = eye_tools.ctrl_property('side')
    primary_axis = eye_tools.ctrl_property('primary_axis')
    # abs_primary_axis = eye_tools.ctrl_property('abs_primary_axis')
    # reverse = eye_tools.ctrl_property('reverse')
    secondary_axis = eye_tools.ctrl_property('secondary_axis')
    definition = eye_tools.ctrl_property('definition')
    center_item = eye_tools.ctrl_property('center_item')
    val_data = eye_tools.ctrl_property('val_data')
    safe_val_data = eye_tools.ctrl_property('safe_val_data')
    type_data = eye_tools.ctrl_property('type_data')

    @property
    def name(self):
        return self.__class__.__name__.lower()

    @property
    def color(self):
        return self.controller.get_color(self.name)

    # @property
    # def eye_loc_attr(self):
    #     return self.eye_loc.eye_loc

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___
    root = eye_tools.ctrl_property('root', '')
    global_setup_grp = eye_tools.ctrl_property('global_setup_grp', '')
    msh_grp = eye_tools.ctrl_property('msh_grp', '')
    system_msh_grp = eye_tools.ctrl_property('system_msh_grp', '')
    eye_radius_attr = eye_tools.ctrl_property('eye_radius_attr', '')
    aim_anim = eye_tools.ctrl_property('aim_anim', '')
    system_grp = eye_tools.ctrl_property('system_grp', '')
    anim_grp = eye_tools.ctrl_property('anim_grp', '')
    build_grp = eye_tools.ctrl_property('build_grp', '')
    build_crv_grp = eye_tools.ctrl_property('build_crv_grp', '')
    build_surf_grp = eye_tools.ctrl_property('build_surf_grp', '')
    revolve_build_crv_grp = eye_tools.ctrl_property(
        'revolve_build_crv_grp', '')
    loft_build_crv_grp = eye_tools.ctrl_property('loft_build_crv_grp', '')
    revolved_surf_grp = eye_tools.ctrl_property('revolved_surf_grp', '')
    lofted_surf_grp = eye_tools.ctrl_property('lofted_surf_grp', '')
    eye_loc = eye_tools.ctrl_property(lib.EYE_LOC_ATTR, '')
    eye_loc_attr = eye_tools.ctrl_property('eye_loc_attr', '')
    eye_skin = eye_tools.ctrl_property('eye_skin', '')
    ffd = eye_tools.ctrl_property('ffd', '')
    msh = eye_tools.ctrl_property('base_msh', '')

    @property
    def system_msh(self):
        return self._system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self._system_msh = system_msh

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Base, self).__init__()
        self.controller = controller
        self._system_msh = None
        # Part Specific attributes
        # self.msh = eye_tools.ctrl_property(
        #     '{}_msh'.format(self.__class__.__name__.lower()), '')

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_anim_grp(self):
        if not self.anim_grp:
            self.global_anim_grp = self._create_global_group('anim')
            self.anim_grp = self._create_group('anim')
            pm.parent(self.anim_grp, self.global_anim_grp)
            pm.parent(self.global_anim_grp, self.root)
        return self.anim_grp

    def _create_skin_grp(self):
        if not self.skin_grp:
            self.skin_grp = self._create_group('skin')
            pm.parent(self.skin_grp, self._grp)
        return self.skin_grp

    def _get_name(self, *args, **kwargs):
        return self.controller.get_name(*args, **kwargs)

    def _create_node(self, name, node_type):
        node = pm.createNode(node_type, n=self._get_name(
            name, node_type, self.side))
        logging.debug('node: {}'.format(node))
        return node

    def _create_global_group(self, name, side=None):
        group_name = self._get_name(name, 'group', side)
        try:
            group = pm.PyNode(group_name)
        except pm.MayaNodeError:
            group = pm.createNode('transform', n=group_name)
        except Exception:
            raise
        logging.debug('global_group: {}'.format(group))
        return group

    def _create_group(self, name):
        node = pm.createNode('transform', n=self._get_name(
            'eye_{}'.format(name), 'group', self.side))
        logging.debug('group: {}'.format(node))
        return node

    def _create_null(self, name):
        node = pm.createNode('transform', n=self._get_name(
            'eye_{}'.format(name), 'transform', self.side))
        logging.debug('null: {}'.format(node))
        return node

    def _create_eye_loc(self):
        self.eye_loc = pm.spaceLocator(
            name=self._get_name('eye', 'locator', self.side))
        logging.debug('self.eye_loc: {}'.format(self.eye_loc))
        pm.parent(self.eye_loc, self.root)

        xforms.matrix_constraint(self.eye_loc, self.msh_grp)
        # pm.parenConstraint(self.msh_grp)
        self.eye_loc.localScale.set([2, 2, 2])

    def _create_msh_system_grps(self):
        self.root = self._create_global_group('root_grp')
        self.global_setup_grp = self._create_global_group('setup')
        self.global_msh_grp = self._create_global_group('msh')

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

        # parent_dict = {
        #     self.global_setup_grp: {
        #         self.system_grp: {
        #             self.build_grp: {
        #                 self.build_crv_grp: {
        #                     self.loft_build_crv_grp: {},
        #                     self.revolve_build_crv_grp: {}},
        #                 self.build_surf_grp: {
        #                     self.revolved_surf_grp: {},
        #                     self.lofted_surf_grp: {}}}}},
        #     self.global_anim_grp: {self.anim_grp},
        #     self.global_msh_grp: {self.msh_grp}}
        pm.parent(self.global_msh_grp, self.root)
        pm.parent(self.global_setup_grp, self.root)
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

        for _ in (self.global_setup_grp, ):
            _.visibility.set(False)

    def _create_control_attribute(self):
        # Create eye_loc attribute
        logging.debug('Adding attr {} on {}...'.format(
            lib.EYE_LOC_ATTR, self.eye_loc))
        # pm.select(clear=True)
        # # self.eye_loc_attr = pm.addAttr(
        # #     self.eye_loc, ln='bob', dt='string')
        self.eye_loc_attr = attributes.add_attr(
            item=self.eye_loc, attr_type='string', ln=lib.EYE_LOC_ATTR, dv='')
        self.val_data_attr = attributes.add_attr(
            item=self.eye_loc, attr_type='string',
            ln=lib.EYE_LOC_VAL_ATTR, dv='')
        self.type_data_attr = attributes.add_attr(
            item=self.eye_loc, attr_type='string',
            ln=lib.EYE_LOC_TYPE_ATTR, dv='')

        logging.debug('self.eye_loc_attr: {}'.format(self.eye_loc_attr))

        # Create control attribute
        attributes.add_attr(self.eye_loc, 'separator', 'eye_controls')
        logging.debug('self.radius: {}'.format(self.radius))
        self.eye_radius_attr = attributes.add_attr(
            self.eye_loc, 'double', 'eye_radius',
            min_value=0.01, max_value=None, dv=self.radius)

    def _connect_control_attribute(self):
        # connect attributes
        pm.connectAttr(self.eye_radius_attr, self.aim_anim_node.radius)

    def _create_render_msh(self):
        self.msh, bs_node = blendshape_tools.add_output_blendshape(
            self.system_msh)
        self.msh = pm.rename(
            self.msh, self._get_name(self.name, 'mesh', self.side))
        logging.debug('self.msh: {}'.format(self.msh))
        pm.parent(self.msh, self.msh_grp)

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
        logging.info('_create_aim_anim: {}'.format(self._create_aim_anim))
        self._create_anim_grp()

        self.aim_anim, self.aim_anim_node = pm.circle(
            normal=self.primary_axis, n=self._get_name(
                'eye_aim', 'controller', self.side))

        self.aim_anim_null = self._create_null('aim_anim')
        self.anim_null = self._create_null('anim')
        pm.parent(self.aim_anim, self.aim_anim_null)
        pm.parent(self.aim_anim_null, self.anim_null)
        pm.parent(self.anim_null, self.anim_grp)

        pm.xform(self.anim_null, ws=True, m=pm.xform(
            self.eye_loc, ws=True, m=True, q=True))

        # self._connect_control_attribute()
        logging.info('self.eye_loc: {}'.format(self.eye_loc))
        attrs = [
            _.attrName() for _ in self.eye_loc.listAttr(ud=True)
            if _.type() != 'string']
        logging.info('Copying attrs:')
        for attr in attrs:
            logging.info('{}- {}'.format(SPACE, attr))

        attributes.report_attributes(self.eye_loc, attrs, self.aim_anim)

        # Place aim_anim_null
        self.aim_anim_null.translate.set(
            [axis * 4 * self.radius for axis in self.primary_axis])

    def _create_skin_system_grp(self):
        self.skin_system_grp = self._create_group('skin_system')
        pm.parent(self.skin_system_grp, self.global_setup_grp)

    def _create_skin_jnt(self):
        self.eye_skin = pm.createNode('joint', n=self._get_name(
            'eye', 'skin_joint', self.side))
        pm.parent(self.eye_skin, self.skin_system_grp)

    def _bind_skin(self):
        pm.skinCluster(
            self.eye_skin, self.system_msh, maximumInfluences=1,
            obeyMaxInfluences=True)

    def _create_aim_system_grp(self):
        self.aim_system_grp = self._create_group('aim_system')
        pm.parent(self.aim_system_grp, self.global_setup_grp)

    def _create_aim_loc(self):
        self.aim_loc = pm.spaceLocator(
            name=self._get_name('eye_aim', 'locator', self.side))
        logging.debug('self.aim_loc: {}'.format(self.aim_loc))

        offset = (0, ) * 3
        logging.info('self.eye_loc: {}'.format(self.eye_loc))

        self.aim_loc_null = self._create_null('aim_loc')

        pm.parent(self.aim_loc, self.aim_loc_null)
        pm.parent(self.aim_loc_null, self.aim_system_grp)

        # aim_axis = axes.get_closest_axis(
        #     self.eye_loc, ignore_axis=self.secondary_axis,
        #     target_world_axis=self.primary_axis)
        # logging.info('aim_axis: {}'.format(aim_axis))

        offset = [
            a + b * self.radius for a, b in zip(offset, self.primary_axis)]

        pm.move(
            offset[0], offset[1], offset[2],
            self.aim_loc_null, objectSpace=True, relative=True)
        pm.connectAttr(self.aim_anim.t, self.aim_loc.t)
        pm.connectAttr(self.aim_anim_null.t, self.aim_loc_null.t)

    def _create_up_loc(self):
        self.up_loc = pm.spaceLocator(
            name=self._get_name('eye_up', 'locator', self.side))
        logging.debug('self.up_loc: {}'.format(self.up_loc))

        pm.parent(self.up_loc, self.aim_system_grp)

        # offset = pm.xform(self.eye_loc, q=True, ws=True, t=True)
        offset = (0, ) * 3
        # pm.parent(self.up_loc, self.eye_loc, r=True)
        # pm.move(self.up_loc)
        logging.info('self.eye_loc: {}'.format(self.eye_loc))
        up_axis = axes.get_closest_axis(
            self.eye_loc, ignore_axis=self.primary_axis,
            target_world_axis=self.secondary_axis)
        logging.info('up_axis: {}'.format(up_axis))

        offset = [a + b * self.radius for a, b in zip(offset, up_axis)]
        pm.move(
            offset[0], offset[1], offset[2],
            self.up_loc, objectSpace=True, relative=True)

    def _connect_aim_system(self):
        logging.info('self.aim_loc: {}'.format(self.aim_loc))
        logging.info('self.eye_skin: {}'.format(self.eye_skin))
        logging.info(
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
        self.ffd, self.lattice, self.lattice_base = lattice_nodes
        logging.info('self.ffd: {}'.format(self.ffd))
        logging.info('self.lattice: {}'.format(self.lattice))
        logging.info('self.lattice_base: {}'.format(self.lattice_base))
        pm.parent(self.lattice, self.ffd_null)
        pm.parent(self.lattice_base, self.ffd_null)
        pm.parent(self.ffd_null, self.ffd_system_grp)
        pm.parent(self.ffd_system_grp, self.global_setup_grp)

        pm.xform(self.ffd_null, matrix=pm.xform(
            self.eye_loc, q=True, ws=True, matrix=True))
        self.ffd_null.s.set((self.radius * 2, ) * 3)

    def _assign_ffd(self):
        logging.info('self.ffd: {}'.format(self.ffd))
        logging.info('self.msh: {}'.format(self.msh))
        pm.lattice(self.ffd, e=True, g=self.msh)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_msh_system_grps()
        self._create_eye_loc()
        self._create_control_attribute()

    def create_rig(self):
        logging.debug('Creating rig base on self.eye_loc: {}'.format(
            self.eye_loc))
        # self._bind_skin()
        self._add_skin_system()
        self._add_aim_system()

    def add_ffd(self):
        self._create_ffd_system()

    def place_eye_loc(self):
        pm.xform(self.eye_loc, ws=True, m=pm.xform(
            self.center_item, q=True, ws=True, m=True))

    def store_model(self, safe_val_data, type_data):
        """store model representation in self.eye_loc_attr."""
        logging.debug('Storing model...')
        logging.debug('{}self.val_data:'.format(SPACE))
        # pprint.pprint(self.val_data)

        logging.debug('{}self.safe_val_data:'.format(SPACE))
        # pprint.pprint(self.safe_val_data)

        logging.debug('{}self.type_data:'.format(SPACE))
        # pprint.pprint(self.type_data)

        pm.setAttr(self.val_data_attr, json.dumps(safe_val_data))
        pm.setAttr(self.type_data_attr, json.dumps(type_data))

    def select(self):
        pm.select(self.eye_loc, replace=True)
