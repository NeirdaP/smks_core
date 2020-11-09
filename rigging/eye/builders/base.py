import logging
from smks_core.utils.maya import attributes, convert_geometries, xforms
import pymel.core as pm


SPACE = ' ' * 4

# Factory


def local_property(name, val):
    name = '_' + name
    logging.info('adding local property {}...'.format(name))

    @property
    def pro(self):
        return getattr(self, name)

    @pro.setter
    def pro(self, val):
        setattr(self, name, val)

    # if not hasattr(instance, name):
    #     logging.info('Instance {} has no {} property'.format(instance, name))
    logging.info('returning property {}...'.format(name))
    return pro


class Base(object):

    # msh_grp =

    def __init__(self, controller):
        super(Base, self).__init__()
        self.controller = controller
        self.msh_grp = local_property('msh_grp', 'Bob')
        print hasattr(self, 'mah_grp')
        print self.msh_grp
        self.msh_grp = 'Lol'
        print self.msh_grp

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    @property
    def side(self):
        return self.controller.side

    @property
    def radius(self):
        return self.controller.radius

    @property
    def primary_axis(self):
        return self.controller.primary_axis

    @property
    def secondary_axis(self):
        return self.controller.secondary_axis

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___

    @property
    def eye_radius_attr(self):
        return self.controller.eye_radius_attr

    @eye_radius_attr.setter
    def eye_radius_attr(self, eye_radius_attr):
        self.controller.eye_radius_attr = eye_radius_attr

    @property
    def aim_anim(self):
        return self.controller.aim_anim

    @aim_anim.setter
    def aim_anim(self, aim_anim):
        self.controller.aim_anim = aim_anim

    @property
    def system_grp(self):
        return self.controller.system_grp

    @system_grp.setter
    def system_grp(self, system_grp):
        self.controller.system_grp = system_grp

    @property
    def anim_grp(self):
        if not self.controller.anim_grp:
            self.global_anim_grp = self._create_global_group('anim')
            self.controller.anim_grp = self._create_group('anim')
            pm.parent(self.controller.anim_grp, self.global_anim_grp)
        return self.controller.anim_grp

    @anim_grp.setter
    def anim_grp(self, anim_grp):
        self.controller.anim_grp = anim_grp

    @property
    def build_grp(self):
        return self.controller.build_grp

    @build_grp.setter
    def build_grp(self, build_grp):
        self.controller.build_grp = build_grp

    @property
    def build_crv_grp(self):
        return self.controller.build_crv_grp

    @build_crv_grp.setter
    def build_crv_grp(self, build_crv_grp):
        self.controller.build_crv_grp = build_crv_grp

    @property
    def build_surf_grp(self):
        return self.controller.build_surf_grp

    @build_surf_grp.setter
    def build_surf_grp(self, build_surf_grp):
        self.controller.build_surf_grp = build_surf_grp

    @property
    def revolve_build_crv_grp(self):
        return self.controller.revolve_build_crv_grp

    @revolve_build_crv_grp.setter
    def revolve_build_crv_grp(self, revolve_build_crv_grp):
        self.controller.revolve_build_crv_grp = revolve_build_crv_grp

    @property
    def loft_build_crv_grp(self):
        return self.controller.loft_build_crv_grp

    @loft_build_crv_grp.setter
    def loft_build_crv_grp(self, loft_build_crv_grp):
        self.controller.loft_build_crv_grp = loft_build_crv_grp

    @property
    def revolved_surf_grp(self):
        return self.controller.revolved_surf_grp

    @revolved_surf_grp.setter
    def revolved_surf_grp(self, revolved_surf_grp):
        self.controller.revolved_surf_grp = revolved_surf_grp

    @property
    def lofted_surf_grp(self):
        return self.controller.lofted_surf_grp

    @lofted_surf_grp.setter
    def lofted_surf_grp(self, lofted_surf_grp):
        self.controller.lofted_surf_grp = lofted_surf_grp

    # @property
    # def msh_grp(self):
    #     return self.controller.msh_grp

    # @msh_grp.setter
    # def msh_grp(self, msh_grp):
    #     self.controller.msh_grp = msh_grp

    @property
    def eye_loc(self):
        return self.controller.eye_loc

    @eye_loc.setter
    def eye_loc(self, eye_loc):
        self.controller.eye_loc = eye_loc

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_name(self, *args, **kwargs):
        return self.controller.get_name(*args, **kwargs)

    def _create_node(self, name, node_type):
        node = pm.createNode(node_type, n=self._get_name(
            name, node_type, self.side))
        logging.info('node: {}'.format(node))
        return node

    def _create_global_group(self, name, side=None):
        node = pm.createNode('transform', n=self._get_name(
            name, 'group', side))
        logging.info('node: {}'.format(node))
        return node

    def _create_group(self, name):
        node = pm.createNode('transform', n=self._get_name(
            'eye_{}'.format(name), 'group', self.side))
        logging.info('node: {}'.format(node))
        return node

    def _create_null(self, name):
        node = pm.createNode('transform', n=self._get_name(
            'eye_{}'.format(name), 'transform', self.side))
        logging.info('node: {}'.format(node))
        return node

    def _create_eye_loc(self):
        self.eye_loc = pm.spaceLocator(
            name=self._get_name('eye', 'locator', self.side))
        logging.info('self.eye_loc: {}'.format(self.eye_loc))

        xforms.matrix_constraint(self.eye_loc, self.msh_grp)
        # pm.parenConstraint(self.msh_grp)
        self.eye_loc.localScale.set([2, 2, 2])

    def _create_system_grps(self):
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
        # self.msh_grp = self._create_group('msh')
        # self.local_property('msh_grp', )
        self.msh_grp = self._create_group('msh')
        logging.info(
            'hasattr(self, msh_grp): {}'.format(hasattr(self, 'msh_grp')))
        logging.info(
            'hasattr(self.controller, msh_grp): {}'.format(hasattr(self.controller, 'msh_grp')))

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
        pm.parent(self.system_grp, self.global_setup_grp)

        pm.parent(self.build_grp, self.system_grp)
        pm.parent(self.build_crv_grp, self.build_grp)
        pm.parent(self.build_surf_grp, self.build_grp)
        pm.parent(self.revolve_build_crv_grp, self.build_crv_grp)
        pm.parent(self.loft_build_crv_grp, self.build_crv_grp)
        pm.parent(self.revolved_surf_grp, self.build_surf_grp)
        pm.parent(self.lofted_surf_grp, self.build_surf_grp)
        pm.parent(self.msh_grp, self.global_msh_grp)

        for _ in (self.global_setup_grp, ):
            _.visibility.set(False)

    def _create_control_attribute(self):
        # create control attribute
        attributes.add_attr(self.eye_loc, 'separator', 'eye_controls')
        self.eye_radius_attr = attributes.add_attr(
            self.eye_loc, 'double', 'eye_radius',
            min_value=0.01, max_value=None, dv=self.radius)

    def _connect_control_attribute(self):
        # connect attributes
        pm.connectAttr(self.eye_radius_attr, self.aim_anim_node.radius)

    def _create_aim_anim(self):
        self.aim_anim, self.aim_anim_node = pm.circle(
            normal=self.primary_axis, n=self._get_name(
                'eye_aim', 'controller', self.side))

        self.aim_anim_null = self._create_null('aim_anim')
        pm.parent(self.aim_anim, self.aim_anim_null)
        pm.parent(self.aim_anim_null, self.anim_grp)

        self._connect_control_attribute()

        # Place aim_anim_null
        self.aim_anim_null.translate.set(
            [axis * 4 * self.radius for axis in self.primary_axis])

    def _create_cornea(self):
        # generate nurbs geometry
        self.cornea_surf, self.cornea_node = pm.sphere(
            ax=self.secondary_axis, r=self.radius,
            s=self.definition, nsp=self.definition, ch=True,
            n=self._get_name('cornea', 'nurbsSurface', self.side))

        # generate poly geometry
        self.cornea_msh = convert_geometries.convert_nurbs_to_poly(
            self.cornea_surf, name=self._get_name('cornea', 'mesh', self.side))
        pm.parent(self.cornea_msh, self.msh_grp)

        # connect attributes
        pm.connectAttr(self.eye_radius_attr, self.cornea_node.radius)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_system_grps()
        self._create_eye_loc()
        self._create_control_attribute()

    def create_rig(self):
        self.create_msh()
        self._create_aim_anim()

    def select(self):
        pm.select(self.eye_loc, replace=True)
