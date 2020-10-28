import logging
from smks_core.utils.python import math_tools
from smks_core.utils.maya import attributes, convert_geometries
from smks_core.utils.maya import hierarchy, joints, xforms
from smks_core.rigging import naming_conventions
import pymel.core as pm
from . import eyeball, iris, pupil


SPACE = ' ' * 4


class EyeBuilder(object):
    def __init__(self, center_item, tip_item, naming_convention=None):
        super(EyeBuilder, self).__init__()
        if naming_convention:
            self.naming_convention = naming_convention
        else:
            self.naming_convention = naming_conventions.NamingConvention()

        self.center_item = center_item
        self.tip_item = tip_item

        # Settings
        self.definition = 32
        self.default_eyeball_sections = 16
        self.default_eyeball_ratio = 0.97
        self.default_iris_radius = 7.0

        # Procedural settings
        self.side = self._get_side()
        self.radius = self._get_radius()
        self.primary_axis = self._get_primary_axis()
        self.secondary_axis = (0, 1, 0)
        self.sign = self._get_sign()
        self.eye_parent = self._get_eye_parent()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_side(self):
        center_side = self.naming_convention.get_side(self.center_item)
        tip_side = self.naming_convention.get_side(self.tip_item)
        if center_side != tip_side:
            raise RuntimeError(
                'Center and tip items have different sides ("{}", "{}"").'
                .format(center_side, tip_side))
        return center_side

    def _get_radius(self):
        """
        Return primary axis based on center and tip items' distance from each
        others.
        """
        logging.debug("Getting radius and axis from center and tip items...")
        radius = xforms.get_distance_between_items(
            self.center_item, self.tip_item)
        logging.debug('{}radius: {}'.format(SPACE, radius))
        return radius

    def _get_primary_axis(self):
        """Return primary axis based on center and tip items' orientation."""
        logging.debug("Getting primary axis from center and tip items...")
        primary_axis = joints.get_smart_main_axis(
            self.center_item, self.tip_item)
        logging.debug('{}primary_axis: {}'.format(SPACE, primary_axis))
        return primary_axis

    def _get_name(self, core_name, item_type, side=None):
        return self.naming_convention.get_name(core_name, item_type, side)

    def _get_sign(self):
        """Return sign based on primary_axis' values."""
        logging.debug("Getting sign from self.axis...")
        sign = math_tools.get_sign(self.primary_axis)
        logging.debug('{}sign: {}'.format(SPACE, sign))
        return sign

    def _get_eye_parent(self):
        """Return center_item's parent."""
        logging.debug("Getting center_item_parent...")
        eye_parent = hierarchy.get_parent(self.center_item)
        logging.debug('{}eye_parent: {}'.format(SPACE, eye_parent))
        return eye_parent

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

    def _create_system_grps(self):
        self.global_setup_grp = self._create_global_group('setup')
        self.global_anim_grp = self._create_global_group('anim')
        self.global_msh_grp = self._create_global_group('msh')

        self.system_grp = self._create_group('system')
        self.anim_grp = self._create_group('anim')
        self.build_grp = self._create_group('build')
        self.build_crv_grp = self._create_group('build_crv')
        self.revolve_build_crv_grp = self._create_group('revolve_build_crv')
        self.loft_build_crv_grp = self._create_group('loft_build_crv')
        self.revolved_surf_grp = self._create_group('revolved_surf')
        self.lofted_surf_grp = self._create_group('lofted_surf')
        self.msh_grp = self._create_group('msh')

        pm.parent(self.system_grp, self.global_setup_grp)
        pm.parent(self.anim_grp, self.global_anim_grp)
        pm.parent(self.build_grp, self.system_grp)
        pm.parent(self.build_crv_grp, self.build_grp)
        pm.parent(self.revolve_build_crv_grp, self.build_crv_grp)
        pm.parent(self.loft_build_crv_grp, self.build_crv_grp)
        pm.parent(self.revolved_surf_grp, self.build_grp)
        pm.parent(self.lofted_surf_grp, self.build_grp)
        pm.parent(self.msh_grp, self.global_msh_grp)

    def _create_aim_anim(self):
        self.aim_anim, self.aim_anim_node = pm.circle(
            normal=self.primary_axis, n=self._get_name(
                'eye_aim', 'controller', self.side))
        pm.parent(self.aim_anim, self.anim_grp)

        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'eye_controls')
        self.eye_radius_attr = attributes.add_attr(
            self.aim_anim, 'double',
            'eye_radius',
            min_value=0.01, max_value=None, dv=self.radius)

        # connect attributes
        pm.connectAttr(
            self.eye_radius_attr, '{}.radius'.format(self.aim_anim_node))

        # generate nurbs geometry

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
        pm.connectAttr(
            self.eye_radius_attr, '{}.radius'.format(self.cornea_node))

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def run(self):
        self._create_system_grps()
        self._create_aim_anim()
        # self._create_cornea()
        for _builder in (eyeball.Eyeball, iris.Iris, pupil.Pupil):
            sub_builder = _builder(self)
            sub_builder.create()
