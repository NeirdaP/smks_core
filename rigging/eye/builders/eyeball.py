import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, shaders
from smks_core.rigging import tools as rig_tools
from . import base
from smks_core.rigging.eye import tools as eye_tools


class Eyeball(base.Base):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # Distant properties
    default_eyeball_ratio = eye_tools.cdistant_property(
        'default_eyeball_ratio')
    default_eyeball_sections = eye_tools.cdistant_property(
        'default_eyeball_sections')
    naming_convention = eye_tools.cdistant_property('naming_convention')
    eyeball_color = eye_tools.cdistant_property('eyeball_color')
    primary_axis = eye_tools.cdistant_property('primary_axis')

    # Local properties
    eyeball_revolve_crv = eye_tools.clocal_property('eyeball_revolve_crv', '')
    eyeball_revolve_crv_node = eye_tools.clocal_property(
        'eyeball_revolve_crv_node', '')
    eyeball_tip_attr = eye_tools.clocal_property('eyeball_tip_attr', '')
    eyeball_radius_attr = eye_tools.clocal_property('eyeball_radius_attr', '')
    eyeball_aperture_attr = eye_tools.clocal_property(
        'eyeball_aperture_attr', '')
    eyeball_shader = eye_tools.clocal_property('eyeball_shader', '')
    eyeball_loft_build_crvs = eye_tools.clocal_property(
        'eyeball_loft_build_crvs', '')

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Eyeball, self).__init__(controller)
        self.controller = controller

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
        logging.info('self.primary_axis : {}'.format(self.primary_axis))
        logging.info('self.default_eyeball_sections : {}'.format(
            self.default_eyeball_sections))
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
        rig_tools.connect_mult(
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
