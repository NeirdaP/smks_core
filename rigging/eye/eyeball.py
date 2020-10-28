import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries
from smks_core.rigging import tools
from . import builder


class Eyeball(builder.EyeBuilder):
    def __init__(self, model):
        super(Eyeball, self).__init__()
        self.model = model

    def create(self):
        # create curve
        circle_nodes = pm.circle(
            sw=180, normal=self.model.secondary_axis,
            n=self._get_name(
                'eyeball_revolve', 'nurbsCurve', self.model.side))
        self.eyeball_revolve_crv = circle_nodes[0]
        self.model.eyeball_revolve_crv_node = circle_nodes[1]
        # self.eyeball_revolve_crv = pm.parent(
        #     self.eyeball_revolve_crv, self.build_crv_grp)[0]
        logging.info('self.eyeball_revolve_crv: {}'.format(
            self.eyeball_revolve_crv))
        pm.parent(self.eyeball_revolve_crv, self.model.revolve_build_crv_grp)
        # pm.setAttr(self.eyeball_revolve_crv.r, *(0, 90, 0))
        logging.info('self.eyeball_revolve_crv: {}'.format(
            self.eyeball_revolve_crv))
        self.eyeball_revolve_crv.rotate.set(0, 90, 0)

        # create control attribute
        attributes.add_attr(
            self.model.aim_anim, 'separator', 'eyeball_controls')
        self.model.eyeball_ratio_attr = attributes.add_attr(
            self.model.aim_anim, 'double',
            'eyeball_ratio',
            min_value=0.01, max_value=1.0,
            dv=self.model.default_eyeball_ratio)

        self.model.eyeball_radius_attr = attributes.add_attr(
            self.model.system_grp, 'double',
            'eyeball_radius',
            min_value=0.01, max_value=None, dv=self.model.radius)

        # generate nurbs geometry
        revolve_nodes = pm.revolve(
            self.eyeball_revolve_crv, axis=self.model.primary_axis,
            sections=self.model.default_eyeball_sections,
            n=self._get_name(
                'eyeball', 'nurbsSurface', self.model.side))
        self.model.eyeball_revolve_surf = revolve_nodes[0]
        self.model.eyeball_revolve_surf_node = revolve_nodes[1]
        pm.parent(
            self.model.eyeball_revolve_surf, self.model.revolved_surf_grp)
        self.model.eyeball_loft_build_crvs = []
        self.model.eyeball_nodes = []
        for u in range(21):
            crv, node = pm.duplicateCurve(
                '{}.u[{}]'.format(
                    self.model.eyeball_revolve_surf, float(u) * (1.0 / 20)),
                ch=True,
                rn=0,
                local=0,
                # relative=True,
                n=self._get_name(
                    'eyeball_loft{}'.format(u + 1),
                    'nurbsCurve', self.model.side))
            crv = pm.PyNode(crv)
            node = pm.PyNode(node)
            pm.parent(crv, self.model.loft_build_crv_grp)[0]
            pm.setAttr('{}.relativeValue'.format(node), True)
            # pm.setAttr('{}.isoparmValue'.format(node), u * (1 / 21))
            self.model.eyeball_loft_build_crvs.append(crv)
            self.model.eyeball_nodes.append(node)

        loft_nodes = pm.loft(
            self.model.eyeball_loft_build_crvs, d=1, ch=True,
            n=self._get_name(
                'eyeball_lofted', 'nurbsSurface', self.model.side))
        self.model.eyeball_lofted_surf = loft_nodes[0]
        self.model.eyeball_surf_node = loft_nodes[1]
        pm.parent(
            self.model.eyeball_lofted_surf, self.model.lofted_surf_grp)

        # generate poly geometry
        self.model.eyeball_msh = convert_geometries.convert_nurbs_to_poly(
            self.model.eyeball_lofted_surf, name=self._get_name(
                'eyeball', 'mesh', self.model.side))
        pm.parent(self.model.eyeball_msh, self.model.msh_grp)

        # connect attributes
        tools.connect_mult(
            self.model.eye_radius_attr, self.model.eyeball_ratio_attr,
            self.model.eyeball_radius_attr)
        pm.connectAttr(self.model.eyeball_radius_attr, '{}.radius'.format(
            self.model.eyeball_revolve_crv_node))
