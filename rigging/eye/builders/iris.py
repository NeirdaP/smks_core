# import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, shaders
from . import base


class Iris(base.Base):
    def __init__(self, controller):
        super(Iris, self).__init__(controller)
        self.controller = controller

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
    def eyeball_loft_build_crvs(self):
        return self.controller.eyeball_loft_build_crvs

    @property
    def iris_end_loft_build_crv(self):
        return self.controller.iris_end_loft_build_crv

    @property
    def iris_color(self):
        return self.controller.iris_color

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
    def iris_depth_attr(self):
        return self.controller.iris_depth_attr

    @iris_depth_attr.setter
    def iris_depth_attr(self, iris_depth_attr):
        self.controller.iris_depth_attr = iris_depth_attr

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create(self):
        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'iris_controls')
        self.iris_radius_attr = attributes.add_attr(
            self.aim_anim, 'double', 'iris_radius',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius)
        self.iris_depth_attr = attributes.add_attr(
            self.aim_anim, 'double', 'iris_depth',
            min_value=-10.0, max_value=10.0, dv=self.default_iris_depth)

        # generate nurbs geometry

        # generate poly geometry

        # connect attributes
        set_range = self._create_node('iris_radius', node_type='setRange')
        pm.connectAttr(self.iris_radius_attr, '{}.valueX'.format(set_range))
        pm.setAttr('{}.oldMaxX'.format(set_range), 10)
        pm.setAttr('{}.oldMinX'.format(set_range), 0)
        pm.setAttr('{}.maxX'.format(set_range), 270)
        pm.setAttr('{}.minX'.format(set_range), 180)
        pm.connectAttr(
            set_range.outValueX, self.eyeball_revolve_crv_node.sweep)

    def finish_creation(self):
        loft_nodes = pm.loft(
            (self.eyeball_loft_build_crvs[-1], self.iris_end_loft_build_crv),
            d=1, ch=True, n=self._get_name(
                'iris_lofted', 'nurbsSurface', self.side))
        self.iris_lofted_surf = loft_nodes[0]
        self.eyeball_surf_node = loft_nodes[1]
        pm.parent(self.iris_lofted_surf, self.lofted_surf_grp)

        self.iris_msh = convert_geometries.convert_nurbs_to_poly(
            self.iris_lofted_surf, name=self._get_name(
                'iris', 'mesh', self.side))
        pm.parent(self.iris_msh, self.msh_grp)
        self.iris_shader = shaders.assign_lambert(
            self.iris_msh, self.iris_shader, use_existing=False)
        self.iris_shader.color.set(self.iris_color)
