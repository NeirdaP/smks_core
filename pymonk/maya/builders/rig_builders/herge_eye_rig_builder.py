from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)


class HergeEyeRigBuilder(FkRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)

    def build(self):
        super().build()
        disconnect_inverse_scales(self.limb.skin_joints)
