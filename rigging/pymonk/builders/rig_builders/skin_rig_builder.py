from smks_core.logging import LOGGER
import pymel.core as pm
from smks_core.rigging.pymonk.builders.rig_builders._base_rig_builder \
    import _BaseRigBuilder
from smks_core.rigging.pymonk.pymonk_exceptions import MissingPymelLimbAttributeError


class SkinRigBuilder(_BaseRigBuilder):
    """
    Rig builder that connects fk controllers either to their corresponding
    skin_joint (if not already receiving connections), or to their
    corresponding fk_joint (in case any other rig like IK rig would have been
    built).
    """
    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)

    @staticmethod
    def _constrain_transforms(leader, follower):
        pm.parentConstraint(leader, follower)
        pm.connectAttr(leader.sx, follower.sx)
        pm.connectAttr(leader.sy, follower.sy)
        pm.connectAttr(leader.sz, follower.sz)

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

        for i, (fk_controller, joint) in enumerate(zip(self.fk_anims, joints)):
            if i == 0:
                first_joint = joint
                parent_limb_hook = first_joint.getParent()
                LOGGER.info(f'parent_limb_hook: {parent_limb_hook}')
                LOGGER.info(f'self.parent.tip_jnt: '
                            f'{self.parent.tip_jnt}')
                # if parent_limb_hook == self.parent_pymel_limb.tip_jnt:
                #     LOGGER.info(
                #         f'parent_limb_hook and self.parent_pymel_limb.tip_jnt '
                #         f'are the same!')
                #     LOGGER.info(f'constraining parent_limb_hook '
                #                 f'{parent_limb_hook} by fk_controller: '
                #                 f'{fk_controller}...')
                #     self._constrain_transforms(fk_controller, parent_limb_hook)
            self._constrain_transforms(fk_controller, joint)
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
