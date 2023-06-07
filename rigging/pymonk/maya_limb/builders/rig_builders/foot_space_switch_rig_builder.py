from smks_core.rigging.pymonk.maya_limb.builders.rig_builders\
    .space_switch_rig_builder import SpaceSwitchRigBuilder


class FootSpaceSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(FootSpaceSwitchRigBuilder, self).__init__(pymel_limb,
                                                        limb_settings)

    @property
    def ik_switch_holder(self):
        # return self.ik_anims[0]
        return self.ik_tip_anim
