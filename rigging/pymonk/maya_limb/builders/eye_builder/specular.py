import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries
from smks_core.rigging import tools as rig_tools
# from smks_core.utils.python.properties import ctrl_property
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder import _abstract


class Specular(_abstract.EyeBuilder):
    _name = 'specular'
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # # Distant properties
    # default_specular_radius = ctrl_property(
    #     'default_specular_radius')
    # default_specular_depth_ratio = ctrl_property(
    #     'default_specular_depth_ratio')
    # default_specular_voffset = ctrl_property(
    #     'default_specular_voffset')
    # default_specular_hoffset = ctrl_property(
    #     'default_specular_hoffset')
    # naming_convention = ctrl_property('naming_convention', '')
    # default_eyeball_sections = ctrl_property(
    #     'default_eyeball_sections')
    # msh = ctrl_property('{}_msh'.format(_name), '')
    # system_msh = ctrl_property('{}_system_msh'.format(_name), '')
    # uv_msh = ctrl_property('{}_uv_msh'.format(_name), '')

    @property
    def system_msh(self):
        return self.controller.specular_system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self.controller.specular_system_msh = system_msh

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, eye_builder):
        super(Specular, self).__init__(eye_builder)
        self.controller = eye_builder

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_build_curves(self):
        circle_nodes = pm.circle(
            sw=5, normal=self.secondary_axis,
            n=self._get_name(self.name, 'nurbsCurve', self.side))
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
            min_value=-10.0, max_value=11.0,
            dv=self.default_specular_depth_ratio)
        self.specular_voffset_attr = attributes.add_attr(
            self.eye_loc, 'double', 'specular_vertical_offset',
            min_value=-10.0, max_value=10.0, dv=self.default_specular_voffset)
        self.specular_hoffset_attr = attributes.add_attr(
            self.eye_loc, 'double', 'specular_horizontal_offset',
            min_value=-10.0, max_value=10.0, dv=self.default_specular_hoffset)

    def _create_system_attributes(self):
        self.specular_depth_attr = attributes.add_attr(
            self.system_grp, 'double', 'specular_depth')

    def _connect_system_attributes(self):
        rig_tools.connect_mult(
            input1=self.eye_radius_attr,
            input2=self.specular_depth_ratio_attr,
            output=self.specular_depth_attr,
            naming_convention=self.naming_convention)

        rig_tools.connect_mult(
            input1=self.specular_depth_attr,
            input2=0.1,
            output=self.specular_revolve_crv_node.radius,
            naming_convention=self.naming_convention)
        # pm.connectAttr(
        #     self.specular_depth_attr, self.specular_revolve_crv_node.radius)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(
            self.specular_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name(self.name, 'nurbsSurface', self.side))
        self.specular_revolve_surf = revolve_nodes[0]
        self.specular_revolve_surf_node = revolve_nodes[1]

        # if not self.reverse:
        #     pm.reverseSurface(self.specular_revolve_surf, d=0, ch=True, rpo=1)
        pm.reverseSurface(self.specular_revolve_surf, d=0, ch=True, rpo=1)

        pm.parent(self.specular_revolve_surf, self.revolved_surf_grp)

    def _connect_control_attributes(self):
        self.specular_set_range = self._create_node(
            self.name, node_type='setRange')

        # Specular Radius (X Channel)
        pm.connectAttr(
            self.specular_radius_attr,
            self.specular_set_range.valueX)
        self.specular_set_range.oldMinX.set(0)
        self.specular_set_range.oldMaxX.set(10)
        self.specular_set_range.minX.set(0)
        self.specular_set_range.maxX.set(45)
        pm.connectAttr(
            self.specular_set_range.outValueX,
            self.specular_revolve_crv_node.sweep)

        # Specular Horizontal Offset (Y Channel)
        pm.connectAttr(
            self.specular_hoffset_attr,
            self.specular_set_range.valueY)
        self.specular_set_range.oldMinY.set(-10)
        self.specular_set_range.oldMaxY.set(10)
        self.specular_set_range.minY.set(-45)
        self.specular_set_range.maxY.set(45)
        pm.connectAttr(
            self.specular_set_range.outValueY,
            self.specular_revolve_surf.rotateY)

        # Specular Vertical Offset (Z Channel)
        pm.connectAttr(
            self.specular_voffset_attr,
            self.specular_set_range.valueZ)
        self.specular_set_range.oldMinZ.set(-10)
        self.specular_set_range.oldMaxZ.set(10)
        self.specular_set_range.minZ.set(-45)
        self.specular_set_range.maxZ.set(45)
        pm.connectAttr(
            self.specular_set_range.outValueZ,
            self.specular_revolve_surf.rotateZ)

    def _create_system_msh(self):
        """Create polygon mesh geometry."""
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.specular_revolve_surf,
            name=self._get_name(
                '{}_system'.format(self.name), 'mesh', self.side))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _unfold_uvs(self):

        pm.polyAutoProjection(self.system_msh, ch=False)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_control_attributes()
        self._create_build_curves()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._create_revolve_surface()
        self._connect_control_attributes()
        self._create_system_msh()
        self._unfold_uvs()
        self._create_render_msh()
        self._assign_shader()
