from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.\
    space_switch_rig_builder import SpaceSwitchRigBuilder


class IkParentSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(IkParentSwitchRigBuilder, self).__init__(pymel_limb,
                                                       limb_settings)

    def build(self):
        self._pre_build()
        self._create_ik_parent_space_switch()
        self._post_build()

    def delete(self):
        pass
