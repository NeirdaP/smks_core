import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, shaders
from smks_core.rigging import blendshape_tools, tools as rig_tools
from smks_core.rigging.eye import tools as eye_tools
from . import base


class Iris(base.Base):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # Distant properties
    primary_axis_name = eye_tools.cdistant_property('primary_axis_name')
    default_pupil_radius = eye_tools.cdistant_property('default_pupil_radius')
    default_iris_radius = eye_tools.cdistant_property('default_iris_radius')
    default_iris_fade = eye_tools.cdistant_property('default_iris_fade')
    default_iris_radius_offset = eye_tools.cdistant_property(
        'default_iris_radius_offset')
    default_iris_inner_depth = eye_tools.cdistant_property(
        'default_iris_inner_depth')
    default_iris_outer_depth = eye_tools.cdistant_property(
        'default_iris_outer_depth')
    default_iris_width = eye_tools.cdistant_property('default_iris_width')
    default_iris_height = eye_tools.cdistant_property('default_iris_height')
    naming_convention = eye_tools.cdistant_property('naming_convention')
    eyeball_aperture_attr = eye_tools.cdistant_property(
        'eyeball_aperture_attr')
    pupil_system_radius_attr = eye_tools.cdistant_property(
        'pupil_system_radius_attr')
    pupil_revolve_surf = eye_tools.cdistant_property('pupil_revolve_surf')
    eyeball_revolve_surf = eye_tools.cdistant_property('eyeball_revolve_surf')

    # Local properties
    eyeball_revolve_crv_node = eye_tools.clocal_property(
        'eyeball_revolve_crv_node', '')
    eyeball_tip_attr = eye_tools.clocal_property('eyeball_tip_attr', '')
    eyeball_radius_attr = eye_tools.clocal_property('eyeball_radius_attr', '')
    iris_inner_loft_build_crv = eye_tools.clocal_property(
        'iris_inner_loft_build_crv', '')
    iris_color = eye_tools.clocal_property('iris_color', '')
    iris_fade_crv = eye_tools.clocal_property('iris_fade_crv', '')
    eyeball_loft_build_crvs = eye_tools.clocal_property(
        'eyeball_loft_build_crvs', '')
    iris_outer_loft_build_crv = eye_tools.clocal_property(
        'iris_outer_loft_build_crv', '')
    iris_system_outer_loft_build_crv = eye_tools.clocal_property(
        'iris_system_outer_loft_build_crv', '')
    iris_depth_min_attr = eye_tools.clocal_property('iris_depth_min_attr', '')
    iris_depth_max_attr = eye_tools.clocal_property('iris_depth_max_attr', '')
    pupil_radius_attr = eye_tools.clocal_property('pupil_radius_attr', '')
    iris_inner_depth_attr = eye_tools.clocal_property('iris_depth_attr', '')
    iris_outer_depth_attr = eye_tools.clocal_property(
        'iris_outer_depth_attr', '')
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
        self.iris_fade_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_fade',
            min_value=0.0, max_value=10.0, dv=self.default_iris_fade)
        self.iris_radius_offset_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_radius_offset',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius_offset)
        self.iris_inner_depth_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_inner_depth',
            min_value=-10.0, max_value=10.0, dv=self.default_iris_inner_depth)
        self.iris_outer_depth_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_outer_depth',
            min_value=-10.0, max_value=0.0, dv=self.default_iris_outer_depth)
        self.iris_width_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_width',
            min_value=0.0, max_value=10.0, dv=self.default_iris_width)
        self.iris_height_attr = attributes.add_attr(
            self.eye_loc, 'double', 'iris_height',
            min_value=0.0, max_value=10.0, dv=self.default_iris_height)

    def _connect_control_attributes(self):
        # connect attributes
        set_range = self._create_node('iris_revolve', node_type='setRange')

        # Iris Radius (X channel)
        pm.connectAttr(self.iris_radius_attr, set_range.valueX)
        set_range.oldMinX.set(0)
        set_range.oldMaxX.set(10)
        set_range.minX.set(180)
        set_range.maxX.set(90)
        pm.connectAttr(
            set_range.outValueX, self.eyeball_revolve_crv_node.sweep)

    def _create_system_attributes(self):
        self.iris_system_radius_attr = attributes.add_attr(
            self.system_grp, 'double', 'iris_radius')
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

    def _create_iris_system_outer_loft_build_curve(self):
        """Create iris outer curve so that a loft can be applyied on it."""
        crv, node = pm.duplicateCurve(
            self.eyeball_revolve_surf.u[0.0], ch=True, rn=0, local=0,
            n=self._get_name(
                'iris_system_outer_loft_build', 'nurbsCurve', self.side))
        self.iris_system_outer_loft_build_crv = pm.PyNode(crv)
        self.iris_system_outer_loft_build_crv_node = pm.PyNode(node)

        self.iris_system_outer_loft_build_crv_node.relativeValue.set(True)
        pm.parent(
            self.iris_system_outer_loft_build_crv, self.loft_build_crv_grp)

    def _create_iris_inner_loft_build_curve(self):
        """
        Has to be called AFTER Pupil creation since it depends on it.
        Create iris inner curve so that a loft can be applyied on it.
        """
        crv, node = pm.duplicateCurve(
            self.pupil_revolve_surf.u[1.0], ch=True, rn=0, local=0,
            n=self._get_name('iris_inner_loft_build', 'nurbsCurve', self.side))
        self.iris_inner_loft_build_crv = pm.PyNode(crv)
        duplicate_curve_node = pm.PyNode(node)

        self.iris_inner_loft_build_crv.rotateX.set(180)
        duplicate_curve_node.relativeValue.set(True)
        pm.parent(self.iris_inner_loft_build_crv, self.loft_build_crv_grp)

    def _create_system_lofted_surface(self):
        """
        Create system lofted surface that will guide final iri outer loft build
        curve.
        """
        loft_nodes = pm.loft(
            [
                self.iris_system_outer_loft_build_crv,
                self.iris_inner_loft_build_crv
            ],
            d=1, ch=True, n=self._get_name(
                'iris_lofted', 'nurbsSurface', self.side))
        self.iris_system_lofted_surf = loft_nodes[0]
        self.iris_system_lofted_surf_node = loft_nodes[1]
        pm.parent(self.iris_system_lofted_surf, self.lofted_surf_grp)

    def _create_iris_outer_loft_build_curve(self):
        """Create iris outer curve so that a loft can be applyied on it."""
        crv, node = pm.duplicateCurve(
            self.iris_system_lofted_surf.u[0.0], ch=True, rn=0, local=0,
            n=self._get_name('iris_outer_loft_build', 'nurbsCurve', self.side))
        self.iris_outer_loft_build_crv = pm.PyNode(crv)
        self.iris_outer_loft_build_crv_node = pm.PyNode(node)

        # self.iris_inner_loft_build_crv.rotateX.set(180)
        self.iris_outer_loft_build_crv_node.relativeValue.set(True)
        pm.parent(self.iris_outer_loft_build_crv, self.loft_build_crv_grp)

    def _create_lofted_surface(self):
        """Create lofted surface that will then be converted to polygon mesh"""
        loft_nodes = pm.loft(
            (self.iris_outer_loft_build_crv, self.iris_inner_loft_build_crv),
            d=1, ch=True, n=self._get_name(
                'iris_lofted', 'nurbsSurface', self.side))
        self.iris_lofted_surf = loft_nodes[0]
        self.iris_lofted_surf_node = loft_nodes[1]
        pm.parent(self.iris_lofted_surf, self.lofted_surf_grp)

    def _create_poly_geometry(self):
        self.iris_msh = convert_geometries.convert_nurbs_to_poly(
            self.iris_lofted_surf, name=self._get_name(
                'iris', 'mesh', self.side))
        pm.parent(self.iris_msh, self.msh_grp)

    def _unfold_uvs(self):
        pm.polyProjection(
            self.iris_msh.faces, ch=True, type='Planar', ibd=True,
            md=self.primary_axis_name)

    def _finish_connect_control_attributes(self):
        set_range = self._create_node('iris_outer', node_type='setRange')

        # Iris Outer Depth (X channel)
        pm.connectAttr(self.iris_outer_depth_attr, set_range.valueX)
        set_range.oldMinX.set(-10)
        set_range.oldMaxX.set(0)
        set_range.minX.set(0.9)
        set_range.maxX.set(1.0)
        pm.connectAttr(
            set_range.outValueX,
            self.iris_system_outer_loft_build_crv_node.isoparmValue)

        # Iris Height (Y channel)
        pm.connectAttr(self.iris_radius_offset_attr, set_range.valueY)
        set_range.oldMinY.set(0)
        set_range.oldMaxY.set(10)
        set_range.minY.set(0.0)
        set_range.maxY.set(1.0)
        pm.connectAttr(
            set_range.outValueY,
            self.iris_outer_loft_build_crv_node.isoparmValue)

        set_range = self._create_node(
            'iris_width_height', node_type='setRange')

        # Iris Height (Y channel)
        pm.connectAttr(self.iris_height_attr, set_range.valueY)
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

    def _create_iris_fade_curve(self):
        self.iris_fade_crv, self.iris_fade_crv_node = pm.duplicateCurve(
            self.iris_lofted_surf.u[0.0],
            ch=True,
            rn=0,
            local=0,
            n=self._get_name('iris_fade', 'nurbsCurve', self.side))
        self.iris_fade_crv = pm.PyNode(self.iris_fade_crv)
        self.iris_fade_crv_node = pm.PyNode(self.iris_fade_crv_node)
        self.iris_fade_crv_node.relativeValue.set(True)
        # self.iris_fade_crv_node.isoparmValue.set(0.5)
        self.eyeball_loft_build_crvs.append(self.iris_fade_crv)

        pm.parent(self.iris_fade_crv, self.loft_build_crv_grp)

    def _connect_iris_fade_attribute(self):
        rig_tools.connect_mult(
            input1=self.iris_fade_attr,
            input2=0.1,
            output=self.iris_fade_crv_node.isoparmValue,
            naming_convention=self.naming_convention)

    def _create_iris_anim(self):
        self.iris_anim, self.iris_anim_node = pm.circle(
            normal=self.primary_axis,
            n=self._get_name('iris', 'controller', self.side))
        pm.parent(self.iris_anim, self.aim_anim, relative=True)
        pm.connectAttr(self.eyeball_aperture_attr, self.iris_anim_node.radius)
        self.iris_anim.overrideEnabled.set(True)
        self.iris_anim.overrideDisplayType.set(1)

    def _create_render_poly_geometry(self):
        output_bs, bs_node = blendshape_tools.add_output_blendshape(
            self.iris_msh)

    def _assign_shader(self):
        self.iris_shader = shaders.assign_lambert(
            self.iris_msh, self.iris_shader, use_existing=False)
        self.iris_shader.color.set(self.iris_color)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_control_attributes()
        self._connect_control_attributes()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._create_iris_system_outer_loft_build_curve()

    def finish_creation(self):
        self._create_iris_inner_loft_build_curve()
        self._create_system_lofted_surface()
        self._create_iris_outer_loft_build_curve()
        self._create_lofted_surface()
        self._create_poly_geometry()
        self._unfold_uvs()
        self._finish_connect_control_attributes()
        self._create_iris_fade_curve()
        self._connect_iris_fade_attribute()

        self.controller.finish_eyeball_creation()

        self._create_render_poly_geometry()
        self._assign_shader()

    def create_rig(self):
        self.create_msh()
        self._create_iris_anim()
