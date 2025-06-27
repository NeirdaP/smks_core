import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.maya.builders.guide_builders.\
    _base_guide_builder import _BaseGuideBuilder

from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.display\
    import set_follower_display
from smks_core.src.pymonk.core.maya.limb_tools import (get_mirror_limb,
                                                       get_limb_followers)


class PostGuideBuilder(_BaseGuideBuilder):

    # region Public Method
    def build(self):
        limb = self.limb
        guides = self.limb.guides
        left_handed = self.limb.left_handed

        # TODO - Implement from_side behavior to avoid cycle connections
        # from_side = TODO - pass is as an argument from the controller?

        # check if auto mirror is active
        auto_mirror = limb.auto_mirror
        if auto_mirror:
            LOGGER.warning('Auto Mirror Guides is not yet implemented.')
            # self._handle_guides_mirror(limb, guides, left_handed)

        self._set_follower()
    # endregion

    # region Private Methods
    @staticmethod
    def _handle_guides_mirror(limb, guides, left_handed):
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
            raise PymonkException('Expected the same amount of '
                                  f'mirror_guides, than guides, got: '
                                  f'{guides_length} guides and '
                                  f'{mirror_guides_length} mirror_guides.')

        if not left_handed:
            # raise NotImplementedError('Right Handed dynamic mirror '
            #                           'is not Implemented.')
            LOGGER.error('Right Handed dynamic mirror is not Implemented.')

        # TODO - Implement fully with from side security to avoid cycles
        # connect_guides_xforms_to_mirror_guides(guides, mirror_guides)

    def _set_follower(self):
        limb = self.limb
        parent = self.parent
        if not parent:
            return

        # parent_guide = parent.base_guide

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

            pm.parentConstraint(limb.model, parent_tip_guide)
            set_follower_display(parent_tip_guide)
    # endregion
