from smks_core.rigging.pymonk.builders.rig_builders.space_switch_rig_builder \
    import SpaceSwitchRigBuilder


class IkParentSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def leader_items(self):
        return self._recursive_get_space_switch_leaders(self.parent)

    def build(self):
        self._pre_build()
        self._create_ik_parent_space_switch()
        self._post_build()
