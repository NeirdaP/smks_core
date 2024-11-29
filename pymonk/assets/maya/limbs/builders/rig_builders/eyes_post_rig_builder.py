from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.assets.maya.limbs.builders.rig_builders.post_rig_builder import \
    PostRigBuilder


class EyesPostRigBuilder(PostRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        disconnect_inverse_scales(self.skin_joints)
