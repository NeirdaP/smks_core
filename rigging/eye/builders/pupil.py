import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries
from smks_core.rigging import tools
from . import base


class Pupil(base.Base):
    def __init__(self, controller):
        super(Pupil, self).__init__(controller)
        self.controller = controller

    @property
    def revolve_build_crv_grp(self):
        return self.controller.revolve_build_crv_grp

    @property
    def default_iris_radius(self):
        return self.controller.default_iris_radius

    @property
    def naming_convention(self):
        return self.controller.naming_convention

    @property
    def default_eyeball_sections(self):
        return self.controller.default_eyeball_sections

    @property
    def loft_build_crv_grp(self):
        return self.controller.loft_build_crv_grp

    # New Properties
    @property
    def pupil_revolve_crv(self):
        return self.controller.pupil_revolve_crv

    @pupil_revolve_crv.setter
    def pupil_revolve_crv(self, pupil_revolve_crv):
        self.controller.pupil_revolve_crv = pupil_revolve_crv

    @property
    def eyeball_loft_build_crvs(self):
        return self.controller.eyeball_loft_build_crvs

    @eyeball_loft_build_crvs.setter
    def eyeball_loft_build_crvs(self, eyeball_loft_build_crvs):
        self.controller.eyeball_loft_build_crvs = eyeball_loft_build_crvs

    @property
    def pupil_revolve_crv_node(self):
        return self.controller.pupil_revolve_crv_node

    @pupil_revolve_crv_node.setter
    def pupil_revolve_crv_node(self, pupil_revolve_crv_node):
        self.controller.pupil_revolve_crv_node = pupil_revolve_crv_node

    @property
    def pupil_max_perimeter_curve_info(self):
        return self.controller.pupil_max_perimeter_curve_info

    @pupil_max_perimeter_curve_info.setter
    def pupil_max_perimeter_curve_info(self, pupil_max_perimeter_curve_info):
        self.controller.pupil_max_perimeter_curve_info = \
            pupil_max_perimeter_curve_info

    @property
    def iris_end_loft_build_crv(self):
        return self.controller.iris_end_loft_build_crv

    @iris_end_loft_build_crv.setter
    def iris_end_loft_build_crv(self, iris_end_loft_build_crv):
        self.controller.iris_end_loft_build_crv = iris_end_loft_build_crv

    def _create_build_curves(self):
        circle_nodes = pm.circle(
            sw=90, normal=self.secondary_axis, n=self._get_name(
                'pupil', 'nurbsCurve', self.side))
        self.pupil_revolve_crv = circle_nodes[0]
        self.pupil_revolve_crv_node = circle_nodes[1]
        pm.parent(self.pupil_revolve_crv, self.revolve_build_crv_grp)

    def _get_pupil_max_radius(self):
        # get last eyeball loft build curv perimeter first
        self.pupil_max_perimeter_curve_info = self._create_node(
            'pupil_max_perimeter', 'curveInfo')

        logging.info('self.eyeball_loft_build_crvs: {}'.format(
            self.eyeball_loft_build_crvs))
        logging.info('self.eyeball_loft_build_crvs[-1]: {}'.format(
            self.eyeball_loft_build_crvs[-1]))
        pm.connectAttr(
            '{}.worldSpace[0]'.format(
                self.eyeball_loft_build_crvs[-1].getShape()),
            '{}.inputCurve'.format(self.pupil_max_perimeter_curve_info))

        tools.connect_mult(
            input1=self.pupil_max_perimeter_curve_info.arcLength,
            input2=6.283185307179586476925286766559,
            output=pm.Attribute('{}.maxX'.format(self.pupil_radius_set_range)),
            operation=2,
            naming_convention=self.naming_convention)
        # get last eyeball loft build curv radius from it (r = 2Pi/Perimeter)

    def _create_pupil_radius_attr(self):
        """Create control attribute and connect them"""
        attributes.add_attr(self.aim_anim, 'separator', 'pupil_controls')
        self.pupil_radius_attr = attributes.add_attr(
            self.aim_anim, 'double', 'pupil_radius',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius)

        self.pupil_radius_set_range = self._create_node(
            'pupil_radius', node_type='setRange')

        self.iris_depth_node = self._create_node(
            'iris_depth', node_type='pointOnCurveInfo')

        # get pupil max radius
        self._get_pupil_max_radius()

        # connect attributes
        pm.setAttr('{}.oldMinX'.format(self.pupil_radius_set_range), 0.0)
        pm.setAttr('{}.oldMaxX'.format(self.pupil_radius_set_range), 10.0)
        pm.setAttr('{}.minX'.format(self.pupil_radius_set_range), 0.0)
        # pm.setAttr('{}.maxX'.format(self.pupil_radius_set_range), 1.0)

        pm.connectAttr(self.pupil_radius_attr, '{}.valueX'.format(
            self.pupil_radius_set_range))
        pm.connectAttr(
            '{}.outValueX'.format(self.pupil_radius_set_range),
            self.pupil_revolve_crv_node.radius)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(
            self.pupil_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name('pupil', 'nurbsSurface', self.side))
        self.pupil_revolve_surf = revolve_nodes[0]
        self.pupil_revolve_surf_node = revolve_nodes[1]
        pm.parent(self.pupil_revolve_surf, self.revolved_surf_grp)

    def _create_iris_end_loft_build_crv(self):
        self.iris_end_loft_build_crv, node = pm.duplicateCurve(
            '{}.u[{}]'.format(self.pupil_revolve_surf, 0.0),
            ch=True, rn=0, local=0,
            # relative=True,
            n=self._get_name('iris_end_loft_build', 'nurbsCurve', self.side))
        pm.parent(self.iris_end_loft_build_crv, self.loft_build_crv_grp)
        pm.setAttr('{}.relativeValue'.format(node), True)
        self.controller.finish_iris_creation()

    def _create_poly_mesh(self):
        """Create polygon mesh geometry."""
        self.pupil_msh = convert_geometries.convert_nurbs_to_poly(
            self.pupil_revolve_surf,
            name=self._get_name('pupil', 'mesh', self.side))
        pm.parent(self.pupil_msh, self.msh_grp)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create(self):
        """Create curve"""
        self._create_build_curves()
        self._create_pupil_radius_attr()
        self._create_revolve_surface()
        self._create_iris_end_loft_build_crv()
        self._create_poly_mesh()
