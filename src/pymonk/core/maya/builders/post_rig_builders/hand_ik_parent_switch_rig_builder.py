from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    recursive_get_space_switch_leaders)
from smks_core.src.pymonk.core.maya.limb_type_tools import \
    get_maya_limb_of_build_type


class HandIkParentSwitchPostRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """
    @property
    def leader_items(self):
        head_limb = get_maya_limb_of_build_type(PymonkEnum.HEAD)
        head_anim = head_limb.fk_anims[0]

        leader_items = recursive_get_space_switch_leaders(self.parent)
        leader_items.append(head_anim)
        return leader_items

    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.limb.ik_base_anim
