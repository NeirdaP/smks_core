from smks_core.pymonk.maya.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)


class RigBuilder(_BaseRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)

    def build(self):
        raise NotImplementedError('Not yet implemented.')
