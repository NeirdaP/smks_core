from smks_core.pymonk.limbs.tools import filter_limbs
from smks_core.pymonk.maya.builders.rig_builders.space_switch_rig_builder\
    import SpaceSwitchRigBuilder


class IkParentSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, limb):
        super().__init__(limb)

    @property
    def leader_items(self):
        return self._recursive_get_space_switch_leaders(self.parent)

    def _get_limb_ik_anim(self, limb_type):
        """
        Get the foot limb through the filter_limb method, and returns its
        first ik anim controller.
        :return:
        """
        filtered_limbs = filter_limbs(limb_label=limb_type,
                                      build_type=limb_type,
                                      side=self.limb.side,
                                      increment=self.limb.increment)
        assert len(filtered_limbs) == 1, (f'Expected only 1 {limb_type} limb, '
                                          f'got: {filtered_limbs}.')
        limb = filtered_limbs[0]
        return limb.ik_anims[0]

    def build(self):
        self._pre_build()
        self._create_ik_parent_space_switch()
        self._post_build()
