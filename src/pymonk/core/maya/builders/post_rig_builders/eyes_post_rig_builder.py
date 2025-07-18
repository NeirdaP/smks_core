from smks_core.src.maya.nodes.xforms.joints.joints import (
    disconnect_inverse_scales)
from smks_core.src.pymonk.core.maya.builders.rig_builders.post_rig_builder\
    import PostRigBuilder


class EyesPostRigBuilder(PostRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        disconnect_inverse_scales(self.limb.skin_joints)
