
# Pymonk - Core - Maya
from smks_core.src.pymonk.core.maya.builders.guide_builders.guide_builder\
    import GuideBuilder


class ThreeSidedGuideBuilder(GuideBuilder):

    @property
    def plane_guides(self):
        return self.guides
