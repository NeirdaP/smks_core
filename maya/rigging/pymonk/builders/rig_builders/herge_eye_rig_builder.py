from smks_core.maya.rigging.pymonk.builders.rig_builders.fk_rig_builder import \
    FkRigBuilder


class HergeEyeRigBuilder(FkRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        super().build()
        self._disconnect_inverse_scales(self.skin_joints)
