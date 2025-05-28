from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    space_switch_rig_builder import SpaceSwitchRigBuilder


class FkParentSwitchRigBuilder(SpaceSwitchRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """
    @log_build
    def build(self):
        # self._pre_build()
        self._create_fk_parent_space_switch()
        # self._post_build()
