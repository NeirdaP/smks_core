import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries
from smks_core.rigging.eye import tools as eye_tools
from . import _abstract


class Pupil(_abstract.Builder):
    _name = 'pupil'
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  Distant properties
    primary_axis_name = eye_tools.ctrl_property('primary_axis_name')
    default_eyeball_sections = eye_tools.ctrl_property(
        'default_eyeball_sections')
    default_pupil_radius = eye_tools.ctrl_property('default_pupil_radius')
    default_pupil_depth = eye_tools.ctrl_property('default_pupil_depth')
    default_pupil_width = eye_tools.ctrl_property('default_pupil_width')
    default_pupil_height = eye_tools.ctrl_property('default_pupil_height')
    iris_inner_depth_attr = eye_tools.ctrl_property('iris_inner_depth_attr')
    iris_depth_min_attr = eye_tools.ctrl_property('iris_depth_min_attr')
    iris_depth_max_attr = eye_tools.ctrl_property('iris_depth_max_attr')
    eyeball_aperture_attr = eye_tools.ctrl_property('eyeball_aperture_attr')

    # Local properties
    pupil_revolve_surf = eye_tools.ctrl_property('pupil_revolve_surf', '')
    msh = eye_tools.ctrl_property('{}_msh'.format(_name), '')
    system_msh = eye_tools.ctrl_property('{}_system_msh'.format(_name), '')
    uv_msh = eye_tools.ctrl_property('{}_uv_msh'.format(_name), '')

    @property
    def system_msh(self):
        return self.controller.pupil_system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self.controller.pupil_system_msh = system_msh

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Pupil, self).__init__(controller)
        self.controller = controller

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_build_curves(self):
        circle_nodes = pm.circle(
            sw=90, normal=self.secondary_axis,
            n=self._get_name('pupil', 'nurbsCurve', self.side))
        self.pupil_revolve_crv = circle_nodes[0]
        self.pupil_revolve_crv_node = circle_nodes[1]
        self.pupil_revolve_crv.rotate.set(180, -90, 0.0)
        pm.parent(self.pupil_revolve_crv, self.revolve_build_crv_grp)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(
            self.pupil_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name(self.name, 'nurbsSurface', self.side))
        self.pupil_revolve_surf = revolve_nodes[0]
        pupil_revolve_surf_node = revolve_nodes[1]

        # Reverse Surface
        # if not self.reverse:
        reverse_surf = self._create_node(
            self.name, node_type='reverseSurface')
        pm.connectAttr(
            pupil_revolve_surf_node.outputSurface,
            reverse_surf.inputSurface)
        pm.connectAttr(
            reverse_surf.outputSurface,
            self.pupil_revolve_surf.getShape().create, force=True)

        pm.parent(self.pupil_revolve_surf, self.revolved_surf_grp)

    def _create_control_attributes(self):
        """Create pupil control attributes"""
        attributes.add_attr(self.eye_loc, 'separator', 'pupil_controls')
        self.pupil_radius_attr = attributes.add_attr(
            self.eye_loc, 'double', 'pupil_radius',
            min_value=0.0, max_value=10.0, dv=self.default_pupil_radius)
        self.pupil_depth_attr = attributes.add_attr(
            self.eye_loc, 'double', 'pupil_depth',
            min_value=-10.0, max_value=10.0, dv=self.default_pupil_depth)
        self.pupil_width_attr = attributes.add_attr(
            self.eye_loc, 'double', 'pupil_width',
            min_value=0.0, max_value=10.0, dv=self.default_pupil_width)
        self.pupil_height_attr = attributes.add_attr(
            self.eye_loc, 'double', 'pupil_height',
            min_value=0.0, max_value=10.0, dv=self.default_pupil_height)

    def _create_system_attributes(self):
        self.pupil_system_radius_attr = attributes.add_attr(
            self.system_grp, 'double', 'pupil_radius')

    def _connect_pupil_attributes(self):
        """Connect pupil control attributes."""
        # Revolve Curve Set Range
        self.pupil_revolve_crv_set_range = self._create_node(
            'pupil_revolve_crv', node_type='setRange')

        # Iris Depth (X Channel)
        # new_min = 10 if self.reverse else -10
        pm.connectAttr(
            self.iris_inner_depth_attr,
            self.pupil_revolve_crv_set_range.valueX)
        self.pupil_revolve_crv_set_range.oldMinX.set(-10)
        self.pupil_revolve_crv_set_range.oldMaxX.set(10)

        reverse = sum(self.primary_axis) < 0
        pm.connectAttr(
            self.iris_depth_max_attr if reverse else self.iris_depth_min_attr,
            self.pupil_revolve_crv_set_range.minX)
        pm.connectAttr(
            self.iris_depth_min_attr if reverse else self.iris_depth_max_attr,
            self.pupil_revolve_crv_set_range.maxX)
        pm.connectAttr(
            self.pupil_revolve_crv_set_range.outValueX,
            self.pupil_revolve_crv.translateX)

        # reverse_mdl = self._create_node(
        #     'pupil_crv_translate', node_type='multDoubleLinear')
        # pm.connectAttr(
        #     self.pupil_revolve_crv_set_range.outValueX, reverse_mdl.input1)
        # reverse_mdl.input2.set(1 if self.reverse else -1)
        # pm.connectAttr(reverse_mdl.output, self.pupil_revolve_crv.translateX)


        # Pupil Radius (Y channel)
        pm.connectAttr(
            self.pupil_radius_attr, self.pupil_revolve_crv_set_range.valueY)
        self.pupil_revolve_crv_set_range.oldMinY.set(0.0)
        self.pupil_revolve_crv_set_range.oldMaxY.set(10)
        self.pupil_revolve_crv_set_range.minY.set(0.0)
        pm.connectAttr(
            self.eyeball_aperture_attr, self.pupil_revolve_crv_set_range.maxY)
        pm.connectAttr(
            self.pupil_revolve_crv_set_range.outValueY,
            self.pupil_system_radius_attr)
        pm.connectAttr(
            self.pupil_system_radius_attr,
            self.pupil_revolve_crv_node.radius)

        # Pupil Depth (Z channel)
        pm.connectAttr(
            self.pupil_depth_attr, self.pupil_revolve_crv_set_range.valueZ)
        self.pupil_revolve_crv_set_range.oldMinZ.set(-10)
        self.pupil_revolve_crv_set_range.oldMaxZ.set(10)
        self.pupil_revolve_crv_set_range.minZ.set(-1)
        self.pupil_revolve_crv_set_range.maxZ.set(1)
        pm.connectAttr(
            self.pupil_revolve_crv_set_range.outValueZ,
            self.pupil_revolve_crv.scaleZ)

        # Revolve Surf Set Range
        self.pupil_revolve_surf_set_range = self._create_node(
            'pupil_revolve_surf', node_type='setRange')

        # Pupil Height (Y channel)
        pm.connectAttr(
            self.pupil_height_attr, self.pupil_revolve_surf_set_range.valueY)
        self.pupil_revolve_surf_set_range.oldMinY.set(0)
        self.pupil_revolve_surf_set_range.oldMaxY.set(10)
        self.pupil_revolve_surf_set_range.minY.set(0.0)
        self.pupil_revolve_surf_set_range.maxY.set(1.0)
        pm.connectAttr(
            self.pupil_revolve_surf_set_range.outValueY,
            self.pupil_revolve_surf.scaleY)

        # Pupil Width (Z channel)
        pm.connectAttr(
            self.pupil_width_attr, self.pupil_revolve_surf_set_range.valueZ)
        self.pupil_revolve_surf_set_range.oldMinZ.set(0)
        self.pupil_revolve_surf_set_range.oldMaxZ.set(10)
        self.pupil_revolve_surf_set_range.minZ.set(0.0)
        self.pupil_revolve_surf_set_range.maxZ.set(1.0)
        pm.connectAttr(
            self.pupil_revolve_surf_set_range.outValueZ,
            self.pupil_revolve_surf.scaleZ)

    def _create_system_msh(self):
        """Create polygon mesh geometry."""
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.pupil_revolve_surf,
            name=self._get_name(
                '{}_system'.format(self.name), 'mesh', self.side))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _create_anim(self):
        self.anim, self.anim_node = pm.circle(
            normal=self.primary_axis, n=self._get_name(
                'pupil', 'controller', self.side))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(
            self.pupil_system_radius_attr, self.anim_node.radius)

        self.anim.overrideEnabled.set(True)
        self.anim.overrideDisplayType.set(2)

    def _unfold_uvs(self):

        pm.polyProjection(
            self.system_msh.faces, ch=False, type='Planar', ibd=True,
            md=self.primary_axis_name)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        """Create curve"""
        self._create_build_curves()
        self._create_revolve_surface()
        self._create_control_attributes()
        self._create_system_attributes()
        self._connect_pupil_attributes()
        self._create_system_msh()
        self._unfold_uvs()
        self._create_render_msh()
        self._assign_shader()
        self.controller.finish_iris_creation()

