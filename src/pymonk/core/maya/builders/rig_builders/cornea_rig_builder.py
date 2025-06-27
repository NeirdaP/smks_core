from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.eye.eye_part_mixin import (
    CorneaMixin)
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    _eye_part_rig_builder import _EyePartRigBuilder


class CorneaRigBuilder(CorneaMixin, _EyePartRigBuilder):
    @log_build
    def build(self):
        """
        Cornea has nothing to build Rig wise.
        Note: old deprecated _create_part_anim method
        """
        LOGGER.info('Doing nothing because Cornea has nothing to build Rig '
                    'wise.')
