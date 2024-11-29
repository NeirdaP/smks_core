from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.assets.maya.limbs.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)


class HergeEyeRigBuilder(FkRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        super().build()
        disconnect_inverse_scales(self.skin_joints)
