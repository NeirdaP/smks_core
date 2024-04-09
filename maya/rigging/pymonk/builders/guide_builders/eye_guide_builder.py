import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.rigging import create
from smks_core.maya.rigging.curve_tools import add_shape_scale_factor_attribute
from smks_core.maya.rigging.pymonk.builders.guide_builders._base_guide_builder \
    import _BaseGuideBuilder

from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)

from smks_core.maya.rigging.pymonk.pymonk_exceptions import MissingGuideParentError
from smks_core.utils.maya.node_types import NodeTypes


class EyeGuideBuilder(_BaseGuideBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _create_guide_node(self, i, parent, radius=1.0):
        """
        Create a single guide node and connect it ti the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limbs
        has.
        """
        limb_segments = self.segments

        naming_kwargs = dict(self.naming_args)
        if not parent:
            raise MissingGuideParentError(f'Expected a parent, got {parent}')
        side_override = self._get_side_override(i)
        extra_part = self._get_base_or_split_node_extra_part(i, side_override)
        naming_kwargs['extra_part'] = extra_part
        guide = create.eye_guide(parent=parent, scale=[1, ] * 3,
                                 **naming_kwargs)
        # Connect new guide to limb_loc specific attribute
        self.connect_multi_element(guide, Ae.GUIDES)
        if not i:
            self.base_guide = guide
            self._place_base_guide()
            LOGGER.info(f'Created self.base_guide: {self.base_guide}')
        elif i == limb_segments:
            self.tip_guide = guide
            LOGGER.info(f'Created self.tip_guide: {self.tip_guide}')
        elif i == limb_segments + 1:
            self.up_guide = guide
            LOGGER.info(f'Created self.up_guide: {self.up_guide}')
        else:
            LOGGER.info(f'Created split_guide: {guide}')
        return guide

    def _guide_eye_radius(self, scale_factor_attribute=None):
        """
        create a distanceBetween node, to get distance between base and tip
        guide and connect the distance in the eye_radius attribute
        """
        LOGGER.info(f'Guiding {self.model} radius...')
        dist_between_node = self._create_node(NodeTypes.DISTANCE_BETWEEN,
                                              extra_part='',
                                              pymonk_type=Ae.GUIDE_SYSTEM_NODES)
        for i, guide in enumerate([self.base_guide, self.tip_guide]):
            pm.connectAttr(guide.getShape(type='locator').worldPosition,
                           f'{dist_between_node}.point{i + 1}')
        self.connect_attr(dist_between_node.distance, 'radius', force=True)
        for axis in pm.listAttr(scale_factor_attribute)[1:]:
            pm.connectAttr(self.model.radius,
            f'{scale_factor_attribute.node()}.{axis}')

    def _create_guides(self):
        limb_segments = self.segments
        guides_range = limb_segments + 2  # add 2 for tip and up
        for i in range(guides_range):
            LOGGER.info('Getting parent from self._get_parent_limb_guide()...')
            parent = self.guides[0] if i else self._get_parent_limb_guide()
            LOGGER.info(f'parent: {parent}')
            if i >= limb_segments:
                LOGGER.info('Getting parent from self.base_guide...')
                LOGGER.info(f'self.base_guide: {self.base_guide}')
                parent = self.base_guide
                LOGGER.info(f'parent: {parent}')
            if not parent:
                raise MissingGuideParentError(f'Expected a parent guide, for '
                                              f'new {self} guide, got: {parent}'
                                              f'.')
            self._create_guide_node(i, parent, radius=0.75 if i else 1)

    def build(self):
        super().build()
        self._place_tip_and_up_guides()

        # self._create_guide_controllers()
        # make eye radius dynamic, based on distance between base and tip guides
        scale_factor_attribute = add_shape_scale_factor_attribute(
            self.base_guide.getShape(type='nurbsCurve'))
        LOGGER.info(f'scale_factor_attribute: {scale_factor_attribute}')
        for locator_shape in self.base_guide.getShapes(type='locator'):
            pm.connectAttr(scale_factor_attribute, locator_shape.localScale)
        self._guide_eye_radius(scale_factor_attribute)
