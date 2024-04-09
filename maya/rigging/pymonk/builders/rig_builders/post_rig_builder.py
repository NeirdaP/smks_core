from smks_core.maya.rigging.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)


class PostRigBuilder(_BaseRigBuilder):
    """
    RigBuilder that should be ran last, after every other builder.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        self._pre_build()
        self._parent_children_elements()
        self._post_build()
