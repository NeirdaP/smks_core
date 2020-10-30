# import logging
import pymel.core as pm
from smks_core.utils.maya import attributes
from . import base


class Iris(base.Base):
    def __init__(self, controller):
        super(Iris, self).__init__(controller)
        self.controller = controller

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
    def iris_crv(self):
        return self.controller.iris_crv

    @property
    def eyeball_revolve_crv_node(self):
        return self.controller.eyeball_revolve_crv_node

    @iris_crv.setter
    def iris_crv(self, iris_crv):
        self.controller.iris_crv = iris_crv

    @property
    def iris_radius_attr(self):
        return self.controller.iris_radius_attr

    @iris_radius_attr.setter
    def iris_radius_attr(self, iris_radius_attr):
        self.controller.iris_radius_attr = iris_radius_attr

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create(self):
        # create curve
        self.iris_crv = pm.circle(
            n=self._get_name(
                core_name='iris', item_type='nurbsCurve', side=self.side))

        # create control attribute
        attributes.add_attr(self.aim_anim, 'separator', 'iris_controls')
        self.iris_radius_attr = attributes.add_attr(
            self.aim_anim, 'double', 'iris_radius',
            min_value=0.0, max_value=10.0, dv=self.default_iris_radius)

        # generate nurbs geometry

        # generate poly geometry

        # connect attributes
        set_range = self._create_node('iris_radius', node_type='setRange')
        pm.connectAttr(self.iris_radius_attr, '{}.valueX'.format(set_range))
        pm.setAttr('{}.oldMaxX'.format(set_range), 10)
        pm.setAttr('{}.oldMinX'.format(set_range), 0)
        pm.setAttr('{}.maxX'.format(set_range), 180)
        pm.setAttr('{}.minX'.format(set_range), 90)
        pm.connectAttr('{}.outValueX'.format(set_range), '{}.sweep'.format(
            self.eyeball_revolve_crv_node))
