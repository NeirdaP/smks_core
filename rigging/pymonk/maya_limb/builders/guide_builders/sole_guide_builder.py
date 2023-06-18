from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.guide_builder \
    import GuideBuilder


class SoleGuideBuilder(GuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(SoleGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.plane_vertices = 4
