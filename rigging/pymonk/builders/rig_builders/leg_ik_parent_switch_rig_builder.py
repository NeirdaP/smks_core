from smks_core.rigging.pymonk.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class LegIkParentSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _get_foot_ik_anim(self):
        """
        Get the foot limb through the filter_limb method, and returns its
        first ik anim controller.
        :return:
        """
        filtered_limbs = self.filter_limbs(limb_type=PymonkEnum.FOOT,
                                           side=self.side,
                                           increment=self.increment)
        assert len(filtered_limbs) == 1, ('Expected only 1 head limb, '
                                          f'got: {filtered_limbs}.')
        foot_limb = filtered_limbs[0]
        return foot_limb.ik_anims[0]

    @property
    def leader_items(self):
        leader_items = self._recursive_get_space_switch_leaders(self.parent)
        foot_ik_anim = self._get_foot_ik_anim()
        leader_items.append(foot_ik_anim)
        return leader_items
