from smks_core.src.maya.nodes.xforms.joints.joints import (
    disconnect_inverse_scales)
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    metacarpal_fk_rig_builder import MetacarpalFkRigBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_fingers_anim)


class FingerFkRigBuilder(MetacarpalFkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    inverse_scale = False
    @log_build
    def build(self):
        """
        Run Fk Rig builder and then connect the fingers attributes
        """
        super().build()

        if not self.inverse_scale:
            disconnect_inverse_scales(self.limb.skin_joints)  # disabled 211

        if self.limb.ik_joints:
            raise NotImplementedError('Please disconnect inverse scales on '
                                      'both fk and ik scales.')

        fingers_anim = get_fingers_anim(self.limb, recursive=True)
        if fingers_anim:
            self._connect_curl(fingers_anim)
