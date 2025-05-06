from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders._base_rig_builder\
    import _BaseRigBuilder


class UpperJawPostRigBuilder(_BaseRigBuilder):
    """
    RigBuilder that should be run last, after every other builder.
    """

    @log_build
    def build(self):
        # self._pre_build()
        self._parent_children_elements()
        # self._post_build()
