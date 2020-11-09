import logging
from smks_core.utils.maya import attributes, convert_geometries, shaders
from smks_core.rigging import tools
import pymel.core as pm
from . import base


class Specular(base.Base):

    def __init__(self, controller):
        super(Specular, self).__init__(controller)
        self.controller = controller
        logging.info('self.msh_grp: {}'.format(self.msh_grp))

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
    def side(self):
        return self.controller.side

    @property
    def radius(self):
        return self.controller.radius

    @property
    def eye_radius_attr(self):
        return self.controller.eye_radius_attr

    @property
    def primary_axis(self):
        return self.controller.primary_axis

    @property
    def secondary_axis(self):
        return self.controller.secondary_axis

    @property
    def eye_loc(self):
        return self.controller.eye_loc

    @property
    def default_specular_radius(self):
        return self.controller.default_specular_radius

    @property
    def default_specular_depth_ratio(self):
        return self.controller.default_specular_depth_ratio

    @property
    def default_specular_voffset(self):
        return self.controller.default_specular_voffset

    @property
    def default_specular_hoffset(self):
        return self.controller.default_specular_hoffset

    @property
    def default_eyeball_sections(self):
        return self.controller.default_eyeball_sections

    @property
    def specular_color(self):
        return self.controller.specular_color

    @property
    def specular_shader(self):
        return self.controller.specular_shader

    @specular_shader.setter
    def specular_shader(self, specular_shader):
        self.controller.specular_shader = specular_shader

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_build_curves(self):
        circle_nodes = pm.circle(
            sw=5, normal=self.secondary_axis,
            n=self._get_name('specular', 'nurbsCurve', self.side))
        self.specular_revolve_crv = circle_nodes[0]
        self.specular_revolve_crv_node = circle_nodes[1]
        self.specular_revolve_crv.rotate.set(0, 90, 180)
        pm.parent(self.specular_revolve_crv, self.revolve_build_crv_grp)

    def _create_control_attributes(self):
        """Create specular control attributes"""
        attributes.add_attr(self.eye_loc, 'separator', 'specular_controls')
        self.specular_radius_attr = attributes.add_attr(
            self.eye_loc, 'double', 'specular_radius',
            min_value=0.0, max_value=10.0, dv=self.default_specular_radius)
        self.specular_depth_ratio_attr = attributes.add_attr(
            self.eye_loc, 'double', 'specular_depth_ratio',
            min_value=-10.0, max_value=10.0,
            dv=self.default_specular_depth_ratio)
        self.specular_voffset_attr = attributes.add_attr(
            self.eye_loc, 'double', 'specular_vertical_offset',
            min_value=0.0, max_value=10.0, dv=self.default_specular_voffset)
        self.specular_hoffset_attr = attributes.add_attr(
            self.eye_loc, 'double', 'specular_horizontal_offset',
            min_value=0.0, max_value=10.0, dv=self.default_specular_hoffset)

    def _create_system_attributes(self):
        self.specular_depth_attr = attributes.add_attr(
            self.system_grp, 'double', 'specular_depth')

    def _connect_system_attributes(self):
        tools.connect_mult(
            input1=self.eye_radius_attr,
            input2=self.specular_depth_ratio_attr,
            output=self.specular_depth_attr,
            naming_convention=self.naming_convention)

        pm.connectAttr(
            self.specular_depth_attr, self.specular_revolve_crv_node.radius)

    def _connect_control_attributes(self):
        self.specular_revolve_crv_set_range = self._create_node(
            'specular_revolve_crv', node_type='setRange')

        # Iris Depth (X Channel)
        pm.connectAttr(
            self.specular_radius_attr,
            self.specular_revolve_crv_set_range.valueX)
        self.specular_revolve_crv_set_range.oldMinX.set(0)
        self.specular_revolve_crv_set_range.oldMaxX.set(10)
        self.specular_revolve_crv_set_range.minX.set(0)
        self.specular_revolve_crv_set_range.maxX.set(45)
        pm.connectAttr(
            self.specular_revolve_crv_set_range.outValueX,
            self.specular_revolve_crv_node.sweep)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(
            self.specular_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name('specular', 'nurbsSurface', self.side))
        self.specular_revolve_surf = revolve_nodes[0]
        self.specular_revolve_surf_node = revolve_nodes[1]

        pm.reverseSurface(self.specular_revolve_surf, d=0, ch=True, rpo=1)

        pm.parent(self.specular_revolve_surf, self.revolved_surf_grp)

    def _create_poly_mesh(self):
        """Create polygon mesh geometry."""
        self.specular_msh = convert_geometries.convert_nurbs_to_poly(
            self.specular_revolve_surf,
            name=self._get_name('specular', 'mesh', self.side))
        pm.parent(self.specular_msh, self.msh_grp)

        self.specular_shader = shaders.assign_lambert(
            self.specular_msh, self.specular_shader, use_existing=False)
        logging.info('self.specular_shader ({}): {}'.format(
            repr(self.specular_shader), self.specular_shader))
        self.specular_shader.color.set(self.specular_color)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_build_curves()
        self._create_control_attributes()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._connect_control_attributes()
        self._create_revolve_surface()
        self._create_poly_mesh()

    def create_rig(self):
        self.create_msh()
