import pymel.core as pm
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder import \
    BaseRigBuilder


class SkinRigBuilder(BaseRigBuilder):
    """
    Rig builder that connects fk controllers either to their corresponding
    skin_joint (if not already receiving connections), or to their
    corresponding fk_joint (in case any other rig like IK rig would have been
    built).
    """
    def __init__(self, pymel_limb, limb_settings):
        super(SkinRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _connect_fk_controllers(self):
        """
        Connect each fk controller either to corresponding skin_joint,
        if not already receiving connections, or to corresponding fk_joint (
        my occur if IK Rig has been built).
        :raises:
            RuntimeError: if no target can be identified for a particular
            fk_controller.
        """
        try:
            joints = self.fk_joints
        except pm.MayaAttributeError:
            joints = self.skin_joints
        for fk_controller, joint in zip(self.fk_controllers, joints):
            pm.parentConstraint(fk_controller, joint)
            pm.scaleConstraint(fk_controller, joint)

    def build(self):
        self._pre_build()
        self._connect_fk_controllers()
        self._post_build()

    def delete(self):
        pass


