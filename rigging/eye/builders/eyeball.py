import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, shaders
from smks_core.rigging import tools
from . import base


class Eyeball(base.Base):
    def __init__(self, controller):
        super(Eyeball, self).__init__(controller)
        self.controller = controller

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    @property
    def naming_convention(self):
        return self.controller.naming_convention

    @property
    def system_grp(self):
        return self.controller.system_grp

    @property
    def aim_anim(self):
        return self.controller.aim_anim

    @property
    def default_eyeball_ratio(self):
        return self.controller.default_eyeball_ratio

    @property
    def default_eyeball_sections(self):
        return self.controller.default_eyeball_sections

    @property
    def revolved_surf_grp(self):
        return self.controller.revolved_surf_grp

    @property
    def loft_build_crv_grp(self):
        return self.controller.loft_build_crv_grp

    @property
    def lofted_surf_grp(self):
        return self.controller.lofted_surf_grp

    @property
    def msh_grp(self):
        return self.controller.msh_grp

    @property
    def eyeball_color(self):
        return self.controller.eyeball_color

    @property
    def eye_loc(self):
        return self.controller.eye_loc

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___
    @property
    def eyeball_revolve_crv(self):
        return self.controller.eyeball_revolve_crv

    @eyeball_revolve_crv.setter
    def eyeball_revolve_crv(self, eyeball_revolve_crv):
        self.controller.eyeball_revolve_crv = eyeball_revolve_crv

    @property
    def eyeball_revolve_crv_node(self):
        return self.controller.eyeball_revolve_crv_node

    @eyeball_revolve_crv_node.setter
    def eyeball_revolve_crv_node(self, eyeball_revolve_crv_node):
        self.controller.eyeball_revolve_crv_node = eyeball_revolve_crv_node

    @property
    def revolve_build_crv_grp(self):
        return self.controller.revolve_build_crv_grp

    @revolve_build_crv_grp.setter
    def revolve_build_crv_grp(self, revolve_build_crv_grp):
        self.controller.revolve_build_crv_grp = revolve_build_crv_grp

    @property
    def eyeball_revolve_surf(self):
        return self.controller.eyeball_revolve_surf

    @eyeball_revolve_surf.setter
    def eyeball_revolve_surf(self, eyeball_revolve_surf):
        self.controller.eyeball_revolve_surf = eyeball_revolve_surf

    @property
    def eyeball_revolve_surf_node(self):
        return self.controller.eyeball_revolve_surf_node

    @eyeball_revolve_surf_node.setter
    def eyeball_revolve_surf_node(self, eyeball_revolve_surf_node):
        self.controller.eyeball_revolve_surf_node = eyeball_revolve_surf_node

    @property
    def eyeball_loft_build_crvs(self):
        return self.controller.eyeball_loft_build_crvs

    @eyeball_loft_build_crvs.setter
    def eyeball_loft_build_crvs(self, eyeball_loft_build_crvs):
        self.controller.eyeball_loft_build_crvs = eyeball_loft_build_crvs

    @property
    def eyeball_shader(self):
        return self.controller.eyeball_shader

    @eyeball_shader.setter
    def eyeball_shader(self, eyeball_shader):
        self.controller.eyeball_shader = eyeball_shader

    @property
    def eyeball_radius_attr(self):
        return self.controller.eyeball_radius_attr

    @eyeball_radius_attr.setter
    def eyeball_radius_attr(self, eyeball_radius_attr):
        self.controller.eyeball_radius_attr = eyeball_radius_attr

    @property
    def eyeball_tip_attr(self):
        return self.controller.eyeball_tip_attr

    @eyeball_tip_attr.setter
    def eyeball_tip_attr(self, eyeball_tip_attr):
        self.controller.eyeball_tip_attr = eyeball_tip_attr

    @property
    def eyeball_aperture_attr(self):
        return self.controller.eyeball_aperture_attr

    @eyeball_aperture_attr.setter
    def eyeball_aperture_attr(self, eyeball_aperture_attr):
        self.controller.eyeball_aperture_attr = eyeball_aperture_attr

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_control_attributes(self):
        # create control attribute
        attributes.add_attr(self.eye_loc, 'separator', 'eyeball_controls')
        self.eyeball_ratio_attr = attributes.add_attr(
            self.eye_loc, 'double',
            'eyeball_ratio',
            min_value=0.01, max_value=1.0,
            dv=self.default_eyeball_ratio)
        self.eyeball_ratio_attr = pm.Attribute(self.eyeball_ratio_attr)

    def _create_build_curves(self):
        # create circle arc curve
        circle_nodes = pm.circle(
            sw=180, normal=self.secondary_axis,
            n=self._get_name('eyeball_revolve', 'nurbsCurve', self.side))
        self.eyeball_revolve_crv = circle_nodes[0]
        self.eyeball_revolve_crv_node = circle_nodes[1]

        # Apply 90 degrees rotation on Y to get the correct portion of the arc
        # for the eyeball revolve
        self.eyeball_revolve_crv.rotate.set(0, 90, 0)

        pm.parent(self.eyeball_revolve_crv, self.revolve_build_crv_grp)
        logging.info('self.eyeball_revolve_crv: {}'.format(
            self.eyeball_revolve_crv))

    def _create_nurbs_geometry(self):
        # generate nurbs geometry
        revolve_nodes = pm.revolve(
            self.eyeball_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name('eyeball', 'nurbsSurface', self.side))
        self.eyeball_revolve_surf = revolve_nodes[0]
        self.eyeball_revolve_surf_node = revolve_nodes[1]
        pm.parent(self.eyeball_revolve_surf, self.revolved_surf_grp)

    def _create_loft_build_curves(self):
        _eyeball_loft_build_crvs = []
        _eyeball_nodes = []
        for u in range(21):
            crv, node = pm.duplicateCurve(
                self.eyeball_revolve_surf.u[float(u) / 20],
                ch=True,
                rn=0,
                local=0,
                n=self._get_name(
                    'eyeball_loft{}'.format(u + 1),
                    'nurbsCurve', self.side))
            crv = pm.PyNode(crv)
            node = pm.PyNode(node)
            pm.parent(crv, self.loft_build_crv_grp)[0]
            pm.setAttr('{}.relativeValue'.format(node), True)
            _eyeball_loft_build_crvs.append(crv)
            _eyeball_nodes.append(node)
        self.eyeball_loft_build_crvs = _eyeball_loft_build_crvs
        self.eyeball_nodes = _eyeball_nodes

    def _create_system_attributes(self):
        self.eyeball_radius_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_radius')
        self.eyeball_aperture_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_aperture')
        self.eyeball_tip_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_tip')

    def _connect_system_attributes(self):
        # Eyeball Radius Attribute
        #   Input
        tools.connect_mult(
            input1=self.eye_radius_attr,
            input2=self.eyeball_ratio_attr,
            output=self.eyeball_radius_attr,
            naming_convention=self.naming_convention)
        #   Output
        pm.connectAttr(
            self.eyeball_radius_attr, self.eyeball_revolve_crv_node.radius)
        self.eyeball_revolve_crv_info = self._create_node(
            'eyeball_revolve_crv', 'curveInfo')
        pm.connectAttr(
            self.eyeball_revolve_crv.getShape().worldSpace[0],
            self.eyeball_revolve_crv_info.inputCurve)
        pm.connectAttr(
            self.eyeball_revolve_crv_info.controlPoints[10].xValue,
            self.eyeball_tip_attr)
        pm.connectAttr(
            self.eyeball_revolve_crv_info.controlPoints[10].zValue,
            self.eyeball_aperture_attr)

    def _create_lofted_surface(self):
        loft_nodes = pm.loft(
            self.eyeball_loft_build_crvs, d=1, ch=True, n=self._get_name(
                'eyeball_lofted', 'nurbsSurface', self.side))
        self.eyeball_lofted_surf = loft_nodes[0]
        self.eyeball_surf_node = loft_nodes[1]
        pm.parent(self.eyeball_lofted_surf, self.lofted_surf_grp)

    def _create_poly_geometry(self):
        # generate poly geometry
        self.eyeball_msh = convert_geometries.convert_nurbs_to_poly(
            self.eyeball_lofted_surf, name=self._get_name(
                'eyeball', 'mesh', self.side))
        pm.parent(self.eyeball_msh, self.msh_grp)

    def _assign_shader(self):
        self.eyeball_shader = shaders.assign_lambert(
            self.eyeball_msh, self.eyeball_shader, use_existing=False)
        self.eyeball_shader.color.set(self.eyeball_color)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_control_attributes()
        self._create_build_curves()
        self._create_nurbs_geometry()
        self._create_loft_build_curves()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._create_lofted_surface()
        self._create_poly_geometry()
        self._assign_shader()

    def create_rig(self):
        self.create_msh()
