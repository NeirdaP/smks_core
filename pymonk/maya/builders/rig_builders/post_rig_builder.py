from smks_core.pymonk.maya.builders.rig_builders._base_rig_builder\
    import _BaseRigBuilder


class PostRigBuilder(_BaseRigBuilder):
    """
    RigBuilder that should be run last, after every other builder.
    """
    def __init__(self, limb):
        super().__init__(limb)

    def build(self):
        self._pre_build()
        self._parent_children_elements()
        self._post_build()
