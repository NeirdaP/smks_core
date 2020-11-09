import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, shaders
from . import base


class Iris(base.Base):
    def __init__(self, controller):
        super(Iris, self).__init__(controller)
        self.controller = controller
        logging.info('self.msh_grp: {}'.format(self.msh_grp))

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    @property
    def side(self):
        return self.controller.side

    @property
    def aim_anim(self):
        return self.controller.aim_anim

    @property
    def default_iris_radius(self):
        return self.controller.default_iris_radius

    @property
    def eyeball_revolve_crv_node(self):
        return self.controller.eyeball_revolve_crv_node

    @property
    def lofted_surf_grp(self):
        return self.controller.lofted_surf_grp

    @property
    def iris_outer_loft_build_crv(self):
        return self.controller.eyeball_loft_build_crvs[-1]

    @property
    def iris_inner_loft_build_crv(self):
        return self.controller.iris_inner_loft_build_crv

    @property
    def iris_color(self):
        return self.controller.iris_color

    @property
    def eyeball_radius_attr(self):
        return self.controller.eyeball_radius_attr

    @property
    def eyeball_tip_attr(self):
        return self.controller.eyeball_tip_attr

    @property
    def eyeball_aperture_attr(self):
        return self.controller.eyeball_aperture_attr

    @property
    def system_grp(self):
        return self.controller.system_grp

    @property
    def default_iris_width(self):
        return self.controller.default_iris_width

    @property
    def default_iris_height(self):
        return self.controller.default_iris_height

    @property
    def primary_axis_name(self):
        return self.controller.primary_axis_name

    @property
    def pupil_radius_attr(self):
        return self.controller.pupil_radius_attr

    @property
    def eye_loc(self):
        return self.controller.eye_loc

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___
    @property
    def iris_crv(self):
        return self.controller.iris_crv

    @iris_crv.setter
    def iris_crv(self, iris_crv):
        self.controller.iris_crv = iris_crv

    @property
    def iris_radius_attr(self):
        return self.controller.iris_radius_attr

    @iris_radius_attr.setter
    def iris_radius_attr(self, iris_radius_attr):
        self.controller.iris_radius_attr = iris_radius_attr

    @property
    def iris_shader(self):
        return self.controller.iris_shader

    @iris_shader.setter
    def iris_shader(self, iris_shader):
        self.controller.iris_shader = iris_shader

    @property
    def default_iris_depth(self):
        return self.controller.default_iris_depth

    @property
    def default_pupil_radius(self):
        return self.controller.default_pupil_radius

    @property
    def iris_depth_attr(self):
        return self.controller.iris_depth_attr

    @iris_depth_attr.setter
    def iris_depth_attr(self, iris_depth_attr):
        self.controller.iris_depth_attr = iris_depth_attr

    @property
    def iris_depth_min_attr(self):
        return self.controller.iris_depth_min_attr

    @iris_depth_min_attr.setter
    def iris_depth_min_attr(self, iris_depth_min_attr):
        self.controller.iris_depth_min_attr = iris_depth_min_attr

    @property
    def iris_depth_max_attr(self):
        return self.controller.iris_depth_max_attr

    @iris_depth_max_attr.setter
    def iris_depth_max_attr(self, iris_depth_max_attr):
        self.controller.iris_depth_max_attr = iris_depth_max_attr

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
        set_range = self._create_node('iris', node_type='setRange')

        # Iris Radius (X channel)
        pm.connectAttr(self.iris_radius_attr, set_range.valueX)
        set_range.oldMinX.set(0)
        set_range.oldMaxX.set(10)
        set_range.minX.set(180)
        set_range.maxX.set(90)
        pm.connectAttr(
            set_range.outValueX, self.eyeball_revolve_crv_node.sweep)

        # Revolve Surf Set Range
        # self.iris_outer_crv_set_range = self._create_node(
        #     'iris_outer_crv', node_type='setRange')

        # Iris Height (Y channel)
        pm.connectAttr(
            self.iris_height_attr, set_range.valueY)
        set_range.oldMinY.set(0)
        set_range.oldMaxY.set(10)
        set_range.minY.set(0.0)
        set_range.maxY.set(1.0)
        pm.connectAttr(
            set_range.outValueY,
            self.iris_outer_loft_build_crv.scaleY)

        # Iris Width (Z channel)
        pm.connectAttr(
            self.iris_width_attr, set_range.valueZ)
        set_range.oldMinZ.set(0)
        set_range.oldMaxZ.set(10)
        set_range.minZ.set(0.0)
        set_range.maxZ.set(1.0)
        pm.connectAttr(
            set_range.outValueZ,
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
