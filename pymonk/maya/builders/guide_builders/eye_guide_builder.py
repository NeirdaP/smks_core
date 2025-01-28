import pymel.core as pm
from pymel.core.nodetypes import NurbsCurve

from smks_core.logging import LOGGER
from smks_core.maya.create.eye_guide import create_eye_guide
from smks_core.maya.nodes.shapes.enums import MayaShapeType

from smks_core.maya.rigging.curve_tools import add_shape_scale_factor_attribute
from smks_core.pymonk.maya.builders.guide_builders._base_guide_builder import (
    _BaseGuideBuilder)

from smks_core.pymonk.maya.limb_attributes import LimbAttribute

from smks_core.maya.nodes.types.enums import MayaDgType
from smks_core.python.object_types import check_type


class EyeGuideBuilder(_BaseGuideBuilder):
    @property
    def _create_guide_function(self):
        return create_eye_guide

    # def _create_guide_node(self, i: int, parent: Transform, radius: float=1.0):
    #     """
    #     Create a single guide node and connect it ti the pymel_Limb
    #     Return an appropriate name for specific guide_node, based on the
    #     current segment value (i) and the total amount of segments the limbs
    #     has.
    #     """
    #     self._check_guide_parent_exists(parent)
    #
    #     side_override = self._get_side_override(i)
    #     self.naming.extra_part = self._get_base_or_split_node_extra_part(
    #             i, side_override)
    #
    #     guide = self._create_guide_function(parent=parent, scale=(1, ) * 3,
    #                              extra_part=extra_part)
    #
    #     self._connect_guide(guide, i)
    #     return guide

    def _guide_eye_radius(self, scale_factor_attribute=None):
        """
        create a distanceBetween node, to get distance between base and tip
        guide and connect the distance in the eye_radius attribute
        """
        LOGGER.info(f'Guiding {self.limb.model} radius...')
        dist_between_node = self._create_node(
                MayaDgType.DISTANCE_BETWEEN, extra_part='',
                pymonk_type=LimbAttribute.GUIDE_SYSTEM_NODES)
        for i, guide in enumerate([self.limb.base_guide, self.limb.tip_guide]):
            pm.connectAttr(guide.getShape(type='locator').worldPosition,
                           f'{dist_between_node}.point{i + 1}')
        self.connect_attr(dist_between_node.distance, LimbAttribute.RADIUS,
                          force=True)
        for axis in pm.listAttr(scale_factor_attribute)[1:]:
            self.limb.model.radius.connect(
                    f'{scale_factor_attribute.node()}.{axis}')

    def build(self):
        LOGGER.info(f'self.naming.core_name: {self.naming.core_name}')
        LOGGER.info(f'self.naming.side: {self.naming.side}')
        super().build()
        self._place_tip_and_up_guides()

        # self._create_guide_controllers()
        # make eye radius dynamic, based on distance between base and tip
        # guides
        base_guide = self.limb.base_guide

        shape_type = MayaShapeType.NURBS_CURVE.value
        check_type(shape_type, str, 'shape_type')
        shape = base_guide.getShape(type=shape_type)
        assert isinstance(shape, NurbsCurve)
        scale_factor_attribute = add_shape_scale_factor_attribute(shape)
        LOGGER.info(f'scale_factor_attribute: {scale_factor_attribute}')

        shape_type = MayaShapeType.LOCATOR.value
        check_type(shape_type, str, 'shape_type')
        for locator_shape in base_guide.getShapes(type=shape_type):
            pm.connectAttr(scale_factor_attribute, locator_shape.localScale)
        self._guide_eye_radius(scale_factor_attribute)
