from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.maya.builders.decorators import log_build
from smks_core.pymonk.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)


class HergeEyeRigBuilder(FkRigBuilder):
    @log_build
    def build(self):
        super().build()
        disconnect_inverse_scales(self.limb.skin_joints)
