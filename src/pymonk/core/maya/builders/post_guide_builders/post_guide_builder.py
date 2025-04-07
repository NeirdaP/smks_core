from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.exceptions.builders import MirrorLimbError
from smks_core.src.pymonk.core.maya.builders.guide_builders.\
    _base_guide_builder import _BaseGuideBuilder

from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_display\
    import set_follower_display
from smks_core.src.pymonk.core.maya.limb_tools import (get_mirror_limb,
                                                       get_limb_followers)


class PostGuideBuilder(_BaseGuideBuilder):

    # region Public Method
    def build(self):
        limb = self.limb
        guides = self.limb.guides

        # check if auto mirror is active
        auto_mirror = limb.auto_mirror
        if not auto_mirror:
            return

        # get mirror limb
        mirror_limb = get_mirror_limb(limb)
        if mirror_limb is None:
            return

        # get mirror guides
        mirror_guides = mirror_limb.guides

        # check self.guides length and mirror guides length
        guides_length = len(guides)
        mirror_guides_length = len(mirror_guides)

        if not guides_length == mirror_guides_length:
            raise PymonkException('Expected the same amount of mirror_guides, '
                                  f'than guides, got: {guides_length} guides '
                                  f'and {mirror_guides_length} mirror_guides.')

        if not self.limb.left_handed:
            # raise NotImplementedError('Right Handed dynamic mirror '
            #                           'is not Implemented.')
            LOGGER.error('Right Handed dynamic mirror is not Implemented.')

        # assume mirror guides are in a -1 scale hierarchy and can have the
        # same local transforms than source guide.
        for guide, mirror_guide in zip(guides, mirror_guides):
            guide.t.connect(mirror_guide.t)
            guide.r.connect(mirror_guide.r)
            guide.s.connect(mirror_guide.s)

        self.set_follower()
    # endregion

    # region Private Methods
    def set_follower(self):
        limb = self.limb
        parent = self.parent
        parent_guide = parent.base_guide
        if parent_guide:
            # if parent has only one child, then set it to follow mode
            children = get_children_limbs(parent)
            if len(children) == 1 and parent.auto_follow:
                parent_tip_guide = parent.tip_guide
                followers = get_limb_followers(limb)
                LOGGER.info(f'Checking if parent: {parent} is already in '
                            f'{limb}\'s followers: {followers}')
                if not parent in followers:
                    LOGGER.info(f'Adding parent: {parent} as a follower of '
                                f'{limb}.')
                    limb.add_follower(parent)
                set_follower_display(parent_tip_guide)
    # endregion
