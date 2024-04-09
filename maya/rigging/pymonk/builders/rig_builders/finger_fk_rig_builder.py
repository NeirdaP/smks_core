from smks_core.logging import LOGGER

from smks_core.maya.rigging.pymonk.builders.rig_builders.metacarpal_fk_rig_builder \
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
        self._disconnect_inverse_scales(self.skin_joints)
        if self.ik_joints:
            raise NotImplementedError('Please disconnect inverse scales on '
                                      'both fk and ik scales.')

        fingers_anim = self.get_fingers_anim(recursive=True)
        if fingers_anim:
            LOGGER.info(f'Connecting finger anims: {fingers_anim}...')
            # self._connect_spread(fingers_anim)  # done by mother class (super)
            self._connect_curl(fingers_anim)
            # self._connect_cup(fingers_anim)  # done by mother class (super)
