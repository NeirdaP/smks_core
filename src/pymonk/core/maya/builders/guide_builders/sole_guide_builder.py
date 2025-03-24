import pymel.core as pm

from smks_core.src.pymonk.core.maya.builders.guide_builders.guide_builder import (
    GuideBuilder)


class SoleGuideBuilder(GuideBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.plane_vertices = 4

    def build(self):
        super().build()
        for i, scale_offset in enumerate(([.5, 1, 1], [1.5, 1, 1])):
            guide = self.limb.split_guides[i]
            initial_position = pm.xform(guide, q=True, ws=True, t=True)
            position = [pos * off for pos, off in zip(initial_position,
                                                      scale_offset)]
            pm.xform(guide, ws=True, t=position)
