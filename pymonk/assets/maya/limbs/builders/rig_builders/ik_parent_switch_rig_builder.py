from smks_core.pymonk.assets.maya.limbs.builders.rig_builders.space_switch_rig_builder import SpaceSwitchRigBuilder


class IkParentSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def leader_items(self):
        return self._recursive_get_space_switch_leaders(self.parent)

    def _get_limb_ik_anim(self, limb_type):
        """
        Get the foot limb through the filter_limb method, and returns its
        first ik anim controller.
        :return:
        """
        filtered_limbs = self.filter_limbs(limb_label=limb_type,
                                           build_type=limb_type,
                                           side=self.side,
                                           increment=self.increment)
        assert len(filtered_limbs) == 1, (f'Expected only 1 {limb_type} limb, '
                                          f'got: {filtered_limbs}.')
        limb = filtered_limbs[0]
        return limb.ik_anims[0]

    def build(self):
        self._pre_build()
        self._create_ik_parent_space_switch()
        self._post_build()
