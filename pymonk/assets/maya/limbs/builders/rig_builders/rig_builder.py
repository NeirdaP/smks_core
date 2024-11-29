from smks_core.pymonk.assets.maya.limbs.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)


class RigBuilder(_BaseRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        raise NotImplementedError('Not yet implemented.')
