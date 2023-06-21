from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder


class FootIkParentSpaceSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(FootIkParentSpaceSwitchRigBuilder, self).__init__(pymel_limb,
                                                                limb_settings)

    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.ik_base_anim

    @property
    def default_ik_parent_leader_index(self):
        return 4
