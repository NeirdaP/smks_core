from smks_core.rigging.pymonk.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class ArmIkParentSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _get_hand_ik_anim(self):
        """
        Get the foot limb through the filter_limb method, and returns its
        first ik anim controller.
        :return:
        """
        filtered_limbs = self.filter_limbs(limb_type=PymonkEnum.HAND,
                                           side=self.side,
                                           increment=self.increment)
        assert len(filtered_limbs) == 1, ('Expected only 1 head limb, '
                                          f'got: {filtered_limbs}.')
        hand_limb = filtered_limbs[0]
        return hand_limb.ik_anims[0]

    @property
    def leader_items(self):
        leader_items = self._recursive_get_space_switch_leaders(self.parent)
        hand_ik_anim = self._get_hand_ik_anim()
        leader_items.append(hand_ik_anim)
        return leader_items
