import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, shaders
from . import base


class Pupil(base.Base):
    def __init__(self, controller):
        super(Pupil, self).__init__(controller)
        self.controller = controller
        logging.info('self.msh_grp: {}'.format(self.msh_grp))

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    @property
    def revolve_build_crv_grp(self):
        return self.controller.revolve_build_crv_grp

    @property
    def default_iris_radius(self):
        return self.controller.default_iris_radius

    @property
    def naming_convention(self):
        return self.controller.naming_convention

    @property
    def default_eyeball_sections(self):
        return self.controller.default_eyeball_sections

    @property
    def loft_build_crv_grp(self):
        return self.controller.loft_build_crv_grp

    @property
    def pupil_color(self):
        return self.controller.pupil_color

    @property
    def default_pupil_radius(self):
        return self.controller.default_pupil_radius

    @property
    def default_pupil_depth(self):
        return self.controller.default_pupil_depth

    @property
    def iris_depth_attr(self):
        return self.controller.iris_depth_attr

    @property
    def iris_depth_min_attr(self):
        return self.controller.iris_depth_min_attr

    @property
    def iris_depth_max_attr(self):
        return self.controller.iris_depth_max_attr

    @property
    def eyeball_aperture_attr(self):
        return self.controller.eyeball_aperture_attr

    @property
    def eye_loc(self):
        return self.controller.eye_loc

    #       __   __
    # |    /  \ /  `  /\  |
    # |___ \__/ \__, /~~\ |___
    @property
    def pupil_revolve_crv(self):
        return self.controller.pupil_revolve_crv

    @pupil_revolve_crv.setter
    def pupil_revolve_crv(self, pupil_revolve_crv):
        self.controller.pupil_revolve_crv = pupil_revolve_crv

    @property
    def eyeball_loft_build_crvs(self):
        return self.controller.eyeball_loft_build_crvs

    @eyeball_loft_build_crvs.setter
    def eyeball_loft_build_crvs(self, eyeball_loft_build_crvs):
        self.controller.eyeball_loft_build_crvs = eyeball_loft_build_crvs

    @property
    def pupil_revolve_crv_node(self):
        return self.controller.pupil_revolve_crv_node

    @pupil_revolve_crv_node.setter
    def pupil_revolve_crv_node(self, pupil_revolve_crv_node):
        self.controller.pupil_revolve_crv_node = pupil_revolve_crv_node

    # @property
    # def pupil_max_perimeter_curve_info(self):
    #     return self.controller.pupil_max_perimeter_curve_info

    # @pupil_max_perimeter_curve_info.setter
    # def pupil_max_perimeter_curve_info(self, pupil_max_perimeter_curve_info):
    #     self.controller.pupil_max_perimeter_curve_info = \
    #         pupil_max_perimeter_curve_info

    @property
    def iris_inner_loft_build_crv(self):
        return self.controller.iris_inner_loft_build_crv

    @iris_inner_loft_build_crv.setter
    def iris_inner_loft_build_crv(self, iris_inner_loft_build_crv):
        self.controller.iris_inner_loft_build_crv = iris_inner_loft_build_crv

    @property
    def pupil_shader(self):
        return self.controller.pupil_shader

    @pupil_shader.setter
    def pupil_shader(self, pupil_shader):
        self.controller.pupil_shader = pupil_shader

    @property
    def default_pupil_width(self):
        return self.controller.default_pupil_width

    @property
    def default_pupil_height(self):
        return self.controller.default_pupil_height

    @property
    def pupil_radius_attr(self):
        return self.controller.pupil_radius_attr

    @pupil_radius_attr.setter
    def pupil_radius_attr(self, pupil_radius_attr):
        self.controller.pupil_radius_attr = pupil_radius_attr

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
        pm.connectAttr(
            self.iris_depth_attr, self.pupil_revolve_crv_set_range.valueX)
        self.pupil_revolve_crv_set_range.oldMinX.set(-10)
        self.pupil_revolve_crv_set_range.oldMaxX.set(10)
        pm.connectAttr(
            self.iris_depth_min_attr,
            self.pupil_revolve_crv_set_range.minX)
        pm.connectAttr(
            self.iris_depth_max_attr,
            self.pupil_revolve_crv_set_range.maxX)
        pm.connectAttr(
            self.pupil_revolve_crv_set_range.outValueX,
            self.pupil_revolve_crv.translateX)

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

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(
            self.pupil_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name('pupil', 'nurbsSurface', self.side))
        self.pupil_revolve_surf = revolve_nodes[0]
        self.pupil_revolve_surf_node = revolve_nodes[1]
        pm.parent(self.pupil_revolve_surf, self.revolved_surf_grp)

    def _create_iris_inner_loft_build_crv(self):
        crv, node = pm.duplicateCurve(
            self.pupil_revolve_surf.u[1.0], ch=True, rn=0, local=0,
            n=self._get_name('iris_end_loft_build', 'nurbsCurve', self.side))
        self.iris_inner_loft_build_crv = pm.PyNode(crv)
        duplicate_curve_node = pm.PyNode(node)

        self.iris_inner_loft_build_crv.rotateX.set(180)
        duplicate_curve_node.relativeValue.set(True)
        pm.parent(self.iris_inner_loft_build_crv, self.loft_build_crv_grp)
        self.controller.finish_iris_creation()

    def _create_poly_mesh(self):
        """Create polygon mesh geometry."""
        self.pupil_msh = convert_geometries.convert_nurbs_to_poly(
            self.pupil_revolve_surf,
            name=self._get_name('pupil', 'mesh', self.side))
        pm.parent(self.pupil_msh, self.msh_grp)

        self.pupil_shader = shaders.assign_lambert(
            self.pupil_msh, self.pupil_shader, use_existing=False)
        logging.info('self.pupil_shader: {}'.format(self.pupil_shader))
        self.pupil_shader.color.set(self.pupil_color)

    def _create_pupil_anim(self):
        self.pupil_anim, self.pupil_anim_node = pm.circle(
            normal=self.primary_axis, n=self._get_name(
                'pupil', 'controller', self.side))
        pm.parent(self.pupil_anim, self.aim_anim, relative=True)
        pm.connectAttr(
            self.pupil_system_radius_attr, self.pupil_anim_node.radius)

        self.pupil_anim.overrideEnabled.set(True)
        self.pupil_anim.overrideDisplayType.set(2)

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
        self._create_iris_inner_loft_build_crv()
        self._create_poly_mesh()

    def create_rig(self):
        self.create_msh()
        self._create_pupil_anim()
