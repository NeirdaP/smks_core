import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging import create
from smks_core.rigging.curve_tools import add_shape_scale_factor_attribute

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum

from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.guide_builder import \
    GuideBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuideParentError


class EyeGuideBuilder(GuideBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeGuideBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_guide_node(self, extra_part, parent=None):
        """
        Create a single guide node and connect it ti the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limb has.
        """
        naming_kwargs = dict(self.naming_args)
        if not parent:
            raise MissingGuideParentError(f'Expected a parent, got {parent}')
        naming_kwargs['extra_part'] = extra_part
        guide = create.eye_guide(parent=parent, scale=[1, ] * 3,
                                 **naming_kwargs)
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_multi_element(guide, AttributesEnum.GUIDES)
        return guide

    def _guide_eye_radius(self, scale_factor_attribute=None):
        """
        create a distanceBetween node, to get distance between base and tip
        guide and connect the distance in the eye_radius attribute
        """
        LOGGER.info(f'Guiding {self.pymel_limb} radius...')
        dist_between_node = self._create_node(
            'distanceBetween', extra_part='',
            pymonk_type=AttributesEnum.GUIDE_SYSTEM_NODES)
        for i, guide in enumerate([self.base_guide, self.tip_guide]):
            pm.connectAttr(guide.getShape(type='locator').worldPosition,
                           f'{dist_between_node}.point{i + 1}')
        pm.connectAttr(dist_between_node.distance, self.pymel_limb.radius)
        for axis in pm.listAttr(scale_factor_attribute)[1:]:
            pm.connectAttr(self.pymel_limb.radius,
                           f'{scale_factor_attribute.node()}.{axis}')

    def build(self):
        super(EyeGuideBuilder, self).build()
        # make eye radius dynamic, based on distance between base and tip guides
        scale_factor_attribute = add_shape_scale_factor_attribute(
            self.base_guide.getShape(type='nurbsCurve'))
        LOGGER.info('scale_factor_attribute: {}'.format(scale_factor_attribute))
        for locator_shape in self.base_guide.getShapes(type='locator'):
            pm.connectAttr(scale_factor_attribute, locator_shape.localScale)
        self._guide_eye_radius(scale_factor_attribute)

    @staticmethod
    def set_maya_to_guide_mode():
        """
        Disable Maya selection of all types except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsCurve=True)
