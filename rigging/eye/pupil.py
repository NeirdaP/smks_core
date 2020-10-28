import logging
import pymel.core as pm
from smks_core.utils.maya import attributes
from . import builder


class Pupil(builder.EyeBuilder):
    def __init__(self, model):
        super(Pupil, self).__init__()
        self.model = model

    def create(self):
        # create curve
        circle_nodes = pm.circle(
            sw=90, normal=self.model.secondary_axis, n=self._get_name(
                'pupil', 'nurbsCurve', self.model.side))
        self.model.pupil_revolve_crv = circle_nodes[0]
        self.model.pupil_revolve_crv_node = circle_nodes[1]

        pm.parent(
            self.model.pupil_revolve_crv, self.model.revolve_build_crv_grp)

        self.model.iris_depth_node = self._create_node(
            'iris_depth', node_type='pointOnCurveInfo')

        # create control attribute
        attributes.add_attr(
            self.model.aim_anim, 'separator', 'pupil_controls')
        self.model.pupil_radius_attr = attributes.add_attr(
            self.model.aim_anim, 'double', 'pupil_radius',
            min_value=0.0, max_value=10.0, dv=self.model.default_iris_radius)

        self.pupil_radius_set_range = self._create_node(
            'pupil_radius', node_type='setRange')

        # connect attributes
        pm.connectAttr(self.model.pupil_radius_attr, '{}.radius'.format(
            self.model.pupil_revolve_crv_node))

        # get pupil max radius
        # get last eyeball loft build curv perimeter first
        self.model.pupil_max_perimeter_curve_info = self._create_node(
            'pupil_max_perimeter', 'curveInfo')

        logging.info('self.model.eyeball_loft_build_crvs: {}'.format(
            self.model.eyeball_loft_build_crvs))
        logging.info('self.model.eyeball_loft_build_crvs[-1]: {}'.format(
            self.model.eyeball_loft_build_crvs[-1]))
        pm.connectAttr(
            '{}.worldSpace[0]'.format(
                self.model.eyeball_loft_build_crvs[-1].getShape()),
            '{}.inputCurve'.format(
                self.model.pupil_max_perimeter_curve_info))

        # get last eyeball loft build curv radius from it (r = 2Pi/Perimeter)

        pm.connectAttr(self.model.pupil_radius_attr, '{}.valueX'.format(
            self.model.pupil_radius_set_range))

        # generate nurbs geometry

        # generate poly geometry
