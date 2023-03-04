from smks_core.rigging import create

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum

from smks_core.rigging.pymonk.maya_limb.builders.guide_builder import \
    GuideBuilder


class RootGuideBuilder(GuideBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootGuideBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_guide_node(self, extra_part, parent=None):
        """
        Create a single guide node and connect it ti the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limb has.
        """
        guide_kwargs = dict(self.guide_kwargs)
        guide_kwargs['extra_part'] = ''
        guide = create.frame(
            parent=self.guides_grp,
            scale=(self.length,) * 3,
            **guide_kwargs
        )
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_multi_element(guide, AttributesEnum.GUIDES)
        return guide
