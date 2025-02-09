from smks_core.pymonk.exceptions import PymonkException
from smks_core.pymonk.maya.builders.guide_builders._base_guide_builder import (
    _BaseGuideBuilder)
from smks_core.pymonk.maya.limb_tools import get_mirror_limb


class PostGuideBuilder(_BaseGuideBuilder):

    def build(self):
        limb = self.limb
        guides = self.limb.guides

        # check if auto mirror is active
        auto_mirror = limb.auto_mirror
        if not auto_mirror:
            return

        # get mirror limb
        mirror_limb = get_mirror_limb(limb)

        # get mirror guides
        mirror_guides = mirror_limb.guides

        # check self.guides length and mirror guides length
        guides_length = len(guides)
        mirror_guides_length = len(mirror_guides)

        if not guides_length == mirror_guides_length:
            raise PymonkException('Expected the same amount of mirror_guides, '
                                  'than guides, got: {guides_length} guides '
                                  'and {mirror_guides_length} mirror_guides.')

        if not self.limb.left_handed:
            raise NotImplementedError('Right Handed dynamic mirror '
                                      'is not Implemented.')

        # assume mirror guides are in a -1 scale hierarchy and can have the
        # same local transforms than source guide.
        for guide, mirror_guide in zip(guides, mirror_guides):
            guide.t.connect(mirror_guide.t)
            guide.r.connect(mirror_guide.r)
            guide.s.connect(mirror_guide.s)
