from smks_core.pymonk.maya.builders.guide_builders._base_guide_builder import (
    _BaseGuideBuilder)
from smks_core.pymonk.maya.limb_tools import get_mirror_limb


class PostGuideBuilder(_BaseGuideBuilder):

    def build(self):
        root = self.root
        limb = self.limb

        # check if auto mirror is active
        auto_mirror = limb.auto_mirror
        if not auto_mirror:
            return

        # get mirror limb
        mirror_limb = get_mirror_limb(limb)

        # get mirror guides
        mirror_guides = len(self.guides)

        # check self.guides length and mirror guides length
        guides_length =
        mirror_guides_length = len(mirror_guides)
        #
