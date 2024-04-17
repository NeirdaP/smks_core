import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.deformers import check_skinnable_geometries

from smks_core.maya.rigging.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.maya.skinning.create import create_skin_cluster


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
        fk_joints = self.fk_joints
        joints = fk_joints if fk_joints else self.skin_joints
        anims = self.fk_anims
        for i, (fk_controller, joint) in enumerate(zip(anims, joints)):
            if i == 0:
                first_joint = joint
                parent_limb_hook = first_joint.getParent()
                parent_tip_joint = self.parent.tip_joint

                if parent_limb_hook:
                    if parent_limb_hook == parent_tip_joint:
                        assert fk_controller, (f'Expected fk_controller, '
                                               f'got: {fk_controller}')
                        assert parent_limb_hook, (f'Expected parent_limb_hook, '
                                                  f'got: {parent_limb_hook}')
                        self._constrain_transforms(fk_controller,
                                                   parent_limb_hook)
            assert fk_controller, (f'Expected fk_controller, got:'
                                   f' {fk_controller}')
            assert joint, f'Expected joint, got: {joint}'

            self._constrain_transforms(fk_controller, joint)

    def _check_limb_geometries(self):
        check_skinnable_geometries(self.limb_geometries)

    def auto_skin(self):
        for geometry in self.limb_geometries:
            skin_cluster = create_skin_cluster(geometry, self.skin_joints)

    def build(self):
        self._pre_build()
        self._check_limb_geometries()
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
