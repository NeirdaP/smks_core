from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_parent_switch_rig_builder import IkParentSwitchRigBuilder


class FootIkParentSpaceSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """
    # region Properties
    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.limb.ik_base_anim

    @property
    def default_ik_parent_leader_index(self):
        return 4
    # endregion
