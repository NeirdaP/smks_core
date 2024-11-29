from smks_core.pymonk.assets.maya.limbs.builders.rig_builders.space_switch_rig_builder import SpaceSwitchRigBuilder


class FkParentSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        self._pre_build()
        self._create_fk_parent_space_switch()
        self._post_build()
