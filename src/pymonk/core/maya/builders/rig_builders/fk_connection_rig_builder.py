from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)


class FkConnectionRigBuilder(_BaseRigBuilder):
    """
    Unused
    """
    @log_build
    def build(self):
        raise NotImplementedError('Please implement build method.')
