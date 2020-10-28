# import logging
import pymel.core as pm
from smks_core.utils.maya import attributes
from . import builder


class Iris(builder.EyeBuilder):
    def __init__(self, model):
        super(Iris, self).__init__()
        self.model = model

    def create(self):
        # create curve
        self.model.iris_crv = pm.circle(
            n=self._get_name(
                core_name='iris',
                item_type='nurbsCurve',
                side=self.model.side))

        # create control attribute
        attributes.add_attr(
            self.model.aim_anim, 'separator', 'iris_controls')
        self.model.iris_radius_attr = attributes.add_attr(
            self.model.aim_anim, 'double', 'iris_radius',
            min_value=0.0, max_value=10.0, dv=self.model.default_iris_radius)

        # generate nurbs geometry

        # generate poly geometry

        # connect attributes
        set_range = self.model._create_node(
            'iris_radius', node_type='setRange')
        pm.connectAttr(self.model.iris_radius_attr, '{}.valueX'.format(
            set_range))
        pm.setAttr('{}.oldMaxX'.format(set_range), 10)
        pm.setAttr('{}.oldMinX'.format(set_range), 0)
        pm.setAttr('{}.maxX'.format(set_range), 180)
        pm.setAttr('{}.minX'.format(set_range), 90)
        pm.connectAttr('{}.outValueX'.format(set_range), '{}.sweep'.format(
            self.model.eyeball_revolve_crv_node))
