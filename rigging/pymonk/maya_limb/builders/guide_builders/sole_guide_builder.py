import pymel.core as pm

from smks_core.rigging.pymonk.maya_limb.builders.guide_builders.guide_builder \
    import GuideBuilder


class SoleGuideBuilder(GuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(SoleGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.plane_vertices = 4

    def build(self):
        super(SoleGuideBuilder, self).build()
        for i, scale_offset in enumerate(([.5, 1, 1], [1.5, 1, 1])):
            guide = self.split_guides[i]
            initial_position = pm.xform(guide, q=True, ws=True, t=True)
            position = [pos * off for pos, off in zip(initial_position,
                                                      scale_offset)]
            pm.xform(guide, ws=True, t=position)
