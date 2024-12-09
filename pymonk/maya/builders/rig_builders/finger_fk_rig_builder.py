from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.maya.builders.rig_builders.metacarpal_fk_rig_builder\
    import MetacarpalFkRigBuilder


class FingerFkRigBuilder(MetacarpalFkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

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

        fingers_anim = self.get_fingers_anim(recursive=True)
        if fingers_anim:
            self._connect_curl(fingers_anim)
