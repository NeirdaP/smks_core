from smks_core.pymonk.assets.maya.limbs.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder


class FootIkParentSpaceSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.ik_base_anim

    @property
    def default_ik_parent_leader_index(self):
        return 4
