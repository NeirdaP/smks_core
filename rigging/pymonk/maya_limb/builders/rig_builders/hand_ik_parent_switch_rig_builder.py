from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_parent_switch_rig_builder import \
    IkParentSwitchRigBuilder


class HandIkParentSwitchRigBuilder(IkParentSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(HandIkParentSwitchRigBuilder, self).__init__(pymel_limb,
                                                           limb_settings)

    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.ik_base_anim
