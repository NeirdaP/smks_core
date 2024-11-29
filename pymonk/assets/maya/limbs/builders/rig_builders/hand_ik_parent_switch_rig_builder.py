from smks_core.pymonk.assets.maya.limbs.builders.rig_builders.ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


class HandIkParentSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _get_head_fk_anim(self):
        """
        Get the head limb through the filter_limb method, and returns its
        first fk anim controller.
        :return:
        """
        limb_type = PymonkEnum.HEAD
        filtered_limbs = self.filter_limbs(limb_label=limb_type,
                                           build_type=limb_type)
        assert len(filtered_limbs) == 1, ('Expected only 1 head limb, '
                                          f'got: {filtered_limbs}.')
        head_limb = filtered_limbs[0]
        return head_limb.fk_anims[0]

    @property
    def leader_items(self):
        leader_items = self._recursive_get_space_switch_leaders(self.parent)
        head_anim = self._get_head_fk_anim()
        leader_items.append(head_anim)
        return leader_items

    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.ik_base_anim
