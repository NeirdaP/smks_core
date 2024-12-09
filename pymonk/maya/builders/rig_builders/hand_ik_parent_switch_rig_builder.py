from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.maya.builders.rig_builders.ik_parent_switch_rig_builder\
    import IkParentSwitchRigBuilder
from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import (
    get_maya_limb_of_type)


class HandIkParentSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def leader_items(self):
        head_limb = get_maya_limb_of_type(PymonkEnum.HEAD)
        head_anim = head_limb.fk_anims[0]

        leader_items = self._recursive_get_space_switch_leaders(self.parent)
        leader_items.append(head_anim)
        return leader_items

    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.limb.ik_base_anim
