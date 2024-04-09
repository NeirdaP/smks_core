from smks_core.maya.rigging.pymonk.builders.rig_builders.post_rig_builder import \
    PostRigBuilder


class EyesPostRigBuilder(PostRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        self._disconnect_inverse_scales(self.skin_joints)
