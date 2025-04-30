from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    recursive_get_space_switch_leaders)


class ArmIkParentSwitchPostRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def leader_items(self):
        leader_items = recursive_get_space_switch_leaders(self.parent)
        hand_ik_anim = self._get_limb_ik_anim(PymonkEnum.HAND)
        leader_items.append(hand_ik_anim)
        return leader_items

    @property
    def default_ik_parent_leader_index(self):
        """
        Make sure that the last leader item (HAND) is used as the default value.
        Returns (int): index of the leader index to be set as default value
        for the parent leader switch enum attribute.
        """
        return len(self.leader_items) - 1
