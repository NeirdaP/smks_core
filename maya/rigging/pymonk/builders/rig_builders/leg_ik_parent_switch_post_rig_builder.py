from smks_core.maya.rigging.pymonk.builders.rig_builders.ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class LegIkParentSwitchPostRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def leader_items(self):
        leader_items = self._recursive_get_space_switch_leaders(self.parent)
        foot_ik_anim = self._get_limb_ik_anim(PymonkEnum.FOOT)
        leader_items.append(foot_ik_anim)
        return leader_items

    @property
    def default_ik_parent_leader_index(self):
        """
        Make sure that the last leder item (FOOT) is used as the default value.
        Returns (int): index of the leader index to be set as default value
        for the parent leader switch enum attribute.
        """
        return len(self.leader_items) - 1
