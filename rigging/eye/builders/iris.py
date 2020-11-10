import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, shaders
from . import base
from smks_core.rigging.eye import tools as eye_tools


class Iris(base.Base):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # Distant properties
    primary_axis_name = eye_tools.clocal_property('primary_axis_name', '')
    default_pupil_radius = eye_tools.clocal_property('default_pupil_radius', '')
    default_iris_radius = eye_tools.clocal_property('default_iris_radius', '')
    default_iris_depth = eye_tools.clocal_property('default_iris_depth', '')
    default_iris_width = eye_tools.clocal_property('default_iris_width', '')
    default_iris_height = eye_tools.clocal_property('default_iris_height', '')
    eyeball_revolve_crv_node = eye_tools.clocal_property(
        'eyeball_revolve_crv_node', '')
    eyeball_tip_attr = eye_tools.clocal_property('eyeball_tip_attr', '')
    eyeball_radius_attr = eye_tools.clocal_property('eyeball_radius_attr', '')
    iris_inner_loft_build_crv = eye_tools.clocal_property(
        'iris_inner_loft_build_crv', '')
    iris_color = eye_tools.clocal_property('iris_color', '')

    @property
    def iris_outer_loft_build_crv(self):
        return self.controller.eyeball_loft_build_crvs[-1]

    # Local properties
    iris_depth_min_attr = eye_tools.clocal_property('iris_depth_min_attr', '')
    iris_depth_max_attr = eye_tools.clocal_property('iris_depth_max_attr', '')
    pupil_radius_attr = eye_tools.clocal_property('pupil_radius_attr', '')
    iris_depth_attr = eye_tools.clocal_property('iris_depth_attr', '')
    iris_shader = eye_tools.clocal_property('iris_shader', '')

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Iris, self).__init__(controller)
        self.controller = controller

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_control_attributes(self):
        # create control attribute
        attributes.add_attr(self.eye_loc, 'separator', 'iris_controls')
        self.iris_radius_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_radius',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius)
        self.iris_depth_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_depth',
            min_value=-10.0, max_value=10.0, dv=self.default_iris_depth)
        self.iris_width_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_width',
            min_value=0.0, max_value=10.0, dv=self.default_iris_width)
        self.iris_height_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_height',
            min_value=0.0, max_value=10.0, dv=self.default_iris_height)

    def _connect_control_attributes(self):
        # connect attributes
        self.iris_set_range = self._create_node('iris', node_type='setRange')

        # Iris Radius (X channel)
        pm.connectAttr(self.iris_radius_attr, self.iris_set_range.valueX)
        self.iris_set_range.oldMinX.set(0)
        self.iris_set_range.oldMaxX.set(10)
        self.iris_set_range.minX.set(180)
        self.iris_set_range.maxX.set(90)
        pm.connectAttr(
            self.iris_set_range.outValueX, self.eyeball_revolve_crv_node.sweep)

    def _finish_connect_control_attributes(self):
        # Iris Height (Y channel)
        pm.connectAttr(
            self.iris_height_attr, self.iris_set_range.valueY)
        self.iris_set_range.oldMinY.set(0)
        self.iris_set_range.oldMaxY.set(10)
        self.iris_set_range.minY.set(0.0)
        self.iris_set_range.maxY.set(1.0)
        pm.connectAttr(
            self.iris_set_range.outValueY,
            self.iris_outer_loft_build_crv.scaleY)

        # Iris Width (Z channel)
        pm.connectAttr(
            self.iris_width_attr, self.iris_set_range.valueZ)
        self.iris_set_range.oldMinZ.set(0)
        self.iris_set_range.oldMaxZ.set(10)
        self.iris_set_range.minZ.set(0.0)
        self.iris_set_range.maxZ.set(1.0)
        pm.connectAttr(
            self.iris_set_range.outValueZ,
            self.iris_outer_loft_build_crv.scaleZ)

    def _create_system_attributes(self):
        self.iris_depth_min_attr = attributes.add_attr(
            self.system_grp, 'double', 'iris_depth_min')
        self.iris_depth_max_attr = attributes.add_attr(
            self.system_grp, 'double', 'iris_depth_max')

    def _connect_system_attributes(self):
        # Min
        self.iris_depth_min_add = self._create_node(
            'iris_depth_min', node_type='addDoubleLinear')
        self.iris_depth_min_mult = self._create_node(
            'iris_depth_max', node_type='multDoubleLinear')

        pm.connectAttr(self.eyeball_tip_attr, self.iris_depth_min_add.input1)
        self.iris_depth_min_mult.input1.set(-.5)
        pm.connectAttr(
            self.eyeball_radius_attr, self.iris_depth_min_mult.input2)
        pm.connectAttr(
            self.iris_depth_min_mult.output, self.iris_depth_min_add.input2)
        pm.connectAttr(
            self.iris_depth_min_add.output, self.iris_depth_min_attr)

        # Max
        self.iris_depth_max_add = self._create_node(
            'iris_depth_max', node_type='addDoubleLinear')
        self.iris_depth_max_mult = self._create_node(
            'iris_depth_max', node_type='multDoubleLinear')
        pm.connectAttr(self.eyeball_tip_attr, self.iris_depth_max_add.input1)

        self.iris_depth_max_mult.input1.set(.5)
        pm.connectAttr(
            self.eyeball_radius_attr, self.iris_depth_max_mult.input2)
        pm.connectAttr(
            self.iris_depth_max_mult.output, self.iris_depth_max_add.input2)
        # pm.connectAttr(
        #     self.eyeball_radius_attr, self.iris_depth_max_add.input2)
        pm.connectAttr(
            self.iris_depth_max_add.output, self.iris_depth_max_attr)

    def _create_iris_anim(self):
        self.iris_anim, self.iris_anim_node = pm.circle(
            normal=self.primary_axis, n=self._get_name(
                'iris', 'controller', self.side))
        pm.parent(self.iris_anim, self.aim_anim, relative=True)
        pm.connectAttr(self.eyeball_aperture_attr, self.iris_anim_node.radius)
        self.iris_anim.overrideEnabled.set(True)
        self.iris_anim.overrideDisplayType.set(1)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_control_attributes()
        self._connect_control_attributes()
        self._create_system_attributes()
        self._connect_system_attributes()

    def finish_creation(self):
        # Create lofted surface
        loft_nodes = pm.loft(
            (self.iris_outer_loft_build_crv, self.iris_inner_loft_build_crv),
            d=1, ch=True, n=self._get_name(
                'iris_lofted', 'nurbsSurface', self.side))
        self.iris_lofted_surf = loft_nodes[0]
        self.eyeball_surf_node = loft_nodes[1]
        pm.parent(self.iris_lofted_surf, self.lofted_surf_grp)

        # Create poly mesh
        self.iris_msh = convert_geometries.convert_nurbs_to_poly(
            self.iris_lofted_surf, name=self._get_name(
                'iris', 'mesh', self.side))
        self.iris_msh = pm.PyNode(self.iris_msh)
        pm.parent(self.iris_msh, self.msh_grp)
        self.iris_shader = shaders.assign_lambert(
            self.iris_msh, self.iris_shader, use_existing=False)
        self.iris_shader.color.set(self.iris_color)

        self._finish_connect_control_attributes()

        # Apply UV planar projection
        self.pupil_radius_attr.set(5.0)
        self.iris_depth_attr.set(0.0)
        pm.polyProjection(
            self.iris_msh.faces, ch=True, type='Planar', ibd=True,
            md=self.primary_axis_name)
        self.pupil_radius_attr.set(self.default_pupil_radius)
        self.iris_depth_attr.set(self.default_iris_depth)

    def create_rig(self):
        self.create_msh()
        self._create_iris_anim()
