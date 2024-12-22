from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.maya.builders.rig_builders.metacarpal_fk_rig_builder\
    import MetacarpalFkRigBuilder
from smks_core.pymonk.maya.limb_tools import get_fingers_anim


class FingerFkRigBuilder(MetacarpalFkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def build(self):
        """
        Run Fk Rig builder and then connect the fingers attributes
        :return:
        """
        super().build()
        disconnect_inverse_scales(self.limb.skin_joints)
        if self.limb.ik_joints:
            raise NotImplementedError('Please disconnect inverse scales on '
                                      'both fk and ik scales.')

        fingers_anim = get_fingers_anim(self.limb, recursive=True)
        if fingers_anim:
            self._connect_curl(fingers_anim)
