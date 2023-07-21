from smks_core.logging import LOGGER
import pymel.core as pm
from smks_core.rigging.pymonk.builders.rig_builders.base_rig_builder \
    import BaseRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import MissingPymelLimbAttributeError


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
        except MissingPymelLimbAttributeError:
            joints = self.skin_joints
        for fk_controller, joint in zip(self.fk_anims, joints):
            pm.parentConstraint(fk_controller, joint)
            pm.connectAttr(fk_controller.sx, joint.sx)
            pm.connectAttr(fk_controller.sy, joint.sy)
            pm.connectAttr(fk_controller.sz, joint.sz)
            # pm.scaleConstraint(fk_controller, joint)

    def build(self):
        self._pre_build()
        try:
            first_fk_controller = self.fk_anims[0]
            scale_null = self.skin_global_scale_null
            LOGGER.info(f'Trying to apply scale constraint from '
                        f'{first_fk_controller} to {scale_null}...')
            pm.parentConstraint(first_fk_controller, scale_null)
            pm.scaleConstraint(first_fk_controller, scale_null)
        except Exception as e:
            LOGGER.warning(str(e))

        self._connect_fk_controllers()
        self._post_build()

    def delete(self):
        pass


