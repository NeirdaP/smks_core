import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.utils.maya.skinning.create import create_skin_cluster


class SkinRigBuilder(_BaseRigBuilder):
    """
    Rig builder that connects fk controllers either to their corresponding
    skin_joint (if not already receiving connections), or to their
    corresponding fk_joint (in case any other rig like IK rig would have been
    built).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def _constrain_transforms(leader, follower):
        LOGGER.info(f'Creating parent constraint from leader: {leader}, '
                    f'to follower: {follower}')
        pm.parentConstraint(leader, follower)
        pm.connectAttr(leader.sx, follower.sx)
        pm.connectAttr(leader.sy, follower.sy)
        pm.connectAttr(leader.sz, follower.sz)

    def _get_fk_anims(self):
        return self.fk_anims

    def _connect_fk_controllers(self):
        """
        Connect each fk controller either to corresponding skin_joint,
        if not already receiving connections, or to corresponding fk_joint (
        my occur if IK Rig has been built).
        :raises:
            RuntimeError: if no target can be identified for a particular
            fk_controller.
        """
        LOGGER.info(f'self: {self}')
        fk_joints = self.fk_joints
        joints = fk_joints if fk_joints else self.skin_joints
        # anims = self._get_fk_anims()
        anims = self.fk_anims
        LOGGER.info(f'anims: {anims}')
        for i, (fk_controller, joint) in enumerate(zip(anims, joints)):
            LOGGER.info(f'fk_controller: {fk_controller}')
            LOGGER.info(f'joint: {joint}')
            if i == 0:
                first_joint = joint
                parent_limb_hook = first_joint.getParent()
                LOGGER.info(f'parent_limb_hook: {parent_limb_hook}')
                parent = self.parent
                parent_tip_joint = self.parent.tip_joint
                LOGGER.info(f'parent: {parent}')
                LOGGER.info(f'parent.model: {parent.model}')
                LOGGER.info(f'parent_tip_joint: {parent_tip_joint}')
                if parent_limb_hook is None:
                    LOGGER.info('parent_limb_hook is None')
                if parent_limb_hook:
                    if parent_limb_hook == parent_tip_joint:
                        LOGGER.info(f'parent_limb_hook and '
                                    f'self.parent_pymel_limb.tip_jnt are the '
                                    f'same!')
                        LOGGER.info(f'constraining parent_limb_hook '
                                    f'{parent_limb_hook} by fk_controller: '
                                    f'{fk_controller}...')
                        assert fk_controller, (f'Expected fk_controller, '
                                               f'got: {fk_controller}')
                        assert parent_limb_hook, (f'Expected parent_limb_hook, '
                                                  f'got: {parent_limb_hook}')
                        self._constrain_transforms(fk_controller,
                                                   parent_limb_hook)
            # pm.scaleConstraint(fk_controller, joint)
            assert fk_controller, (f'Expected fk_controller, got:'
                                   f' {fk_controller}')
            assert joint, f'Expected joint, got: {joint}'

            self._constrain_transforms(fk_controller, joint)

    def auto_skin(self):
        for geometry in self.limb_geometries:
            skin_cluster = create_skin_cluster(geometry, self.skin_joints)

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
        if self.limb_geometries:
            self.auto_skin()
        self._post_build()
