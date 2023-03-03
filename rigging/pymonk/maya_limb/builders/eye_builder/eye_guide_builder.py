from smks_core.rigging import create

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum

from smks_core.rigging.pymonk.maya_limb.builders.guide_builder import \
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
        guide_kwargs = dict(self.guide_kwargs)
        if not parent:
            raise MissingGuideParentError(f'Expected a parent, got {parent}')
        guide_kwargs['extra_part'] = extra_part
        guide = create.eye_guide(
            parent=parent,
            scale=[1, ] * 3,
            **guide_kwargs
        )
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_element(guide, AttributesEnum.GUIDES)
        return guide
