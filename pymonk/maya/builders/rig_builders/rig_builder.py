from smks_core.pymonk.maya.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)


class RigBuilder(_BaseRigBuilder):
    def build(self):
        raise NotImplementedError('Not yet implemented.')

    def actorize_msh_grp(self, mode=None):
        pass
