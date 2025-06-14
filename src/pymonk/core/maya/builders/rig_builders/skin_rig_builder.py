import pymel.core as pm
from maya import cmds

from smks_core.src.exceptions import RigModeError
from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.deformers.get import check_skinnable_geometries
from smks_core.src.maya.rigging.enums import RigMode
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.exceptions.limbs.anims import NoAnimsError
from smks_core.src.pymonk.core.maya.builders.decorators import log_build

from smks_core.src.pymonk.core.maya.builders.rig_builders._base_rig_builder\
    import _BaseRigBuilder
from smks_core.src.maya.nodes.deformers.skin_clusters.create import (
    create_skin_cluster)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class SkinRigBuilder(_BaseRigBuilder):
    """
    Rig builder that connects fk controllers either to their corresponding
    skin_joint (if not already receiving connections), or to their
    corresponding fk_joint (in case any other rig like IK rig would have been
    built).
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({
            LimbAttribute.FK_CHAIN_CONNECTED_SKIN_NULLS,
            LimbAttribute.CONNECTED_NULLS})

    # region Public Methods
    def auto_skin(self):
        for geometry in self.limb_geometries:
            skin_cluster = create_skin_cluster(geometry, self.limb.skin_joints)

    @log_build
    def build(self):
        # self._pre_build()
        self._check_limb_geometries()
        try:
            first_fk_controller = self.limb.fk_anims[0]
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
        # self._post_build()
    # endregion

    # Private Methods
    def _add_joint_orig_null(self, joint, i: int):
        """
        Detach first fk joint from its parent.
        Returns:

        """
        return self._add_joint_null(joint, i, extra_part='orig')

    def _add_fk_chain_connected_skin_null(self, joint, i: int):
        """
        Detach first fk joint from its parent.
        Returns:

        """
        return self._add_joint_null(
                joint, i, extra_part='fk_chain_connected',
                special_element=LimbAttribute.FK_CHAIN_CONNECTED_SKIN_NULLS)

    def _add_joint_null(self, joint, i: int, extra_part: str,
                        special_element=None):
        """
        Detach first fk joint from its parent.
        Returns:

        """
        LOGGER.info(f'self: {self} joint: {joint}.')

        joint_null = self._create_null(f'{i}_fk_{extra_part}',
                                       matrix=get_world_matrix(f'{joint}'),
                                       parent=joint.getParent())
        if special_element:
            self.connect_multi(joint_null, LimbAttribute.CONNECTED_NULLS,
                               plug_name=LimbAttribute.LIMB_PART_LABEL)
        pm.parent(joint, joint_null)
        return joint_null

    def _constrain_transforms(self, leader, follower):
        rig_mode = self.limb.rig_mode
        if self.limb.rig_mode_is_constraint:
            pm.parentConstraint(leader, follower)
        elif self.limb.rig_mode_is_connection:
            for channel in 'tr':
                for axis in 'xyz':
                    attr = f'{channel}{axis}'
                    cmds.connectAttr(f'{leader}.{attr}', f'{follower}.{attr}')
        else:
            raise RigModeError(f'Expected RigMode from {RigMode}, got: '
                               f'{rig_mode}')

    @staticmethod
    def _connect_scales(leader, follower):
        leader.sx.connect(follower.sx)
        leader.sy.connect(follower.sy)
        leader.sz.connect(follower.sz)

    def _get_orig_and_connected_nulls(self, joint, i=0):
        if self.limb.rig_mode_is_connection:
            orig_null = self._add_joint_orig_null(joint, i)
            connected_skin_null = self._add_fk_chain_connected_skin_null(joint,
                                                                         i)
        else:
            orig_null = None
            connected_skin_null = None
        return orig_null, connected_skin_null

    def _constraint_parent_tip_joint(self, first_joint, orig_null, fk_anim):
        parent_limb_hook = first_joint.getParent()
        parent_tip_joint = self.parent.tip_joint
        if orig_null:
            parent_rig_mode = self.parent.rig_mode
            if parent_rig_mode == RigMode.PARENT_CONSTRAINT:
                LOGGER.info(f'self.limb: {self.limb}\'s parent ('
                            f'{self.parent}) is not remote. Parenting '
                            f'orig_null to: {self.root_fix_skin}.')
                pm.parent(orig_null, self.root_fix_skin)
            elif self.parent.rig_mode == RigMode.CONNECTION:
                parent_remote_skin_joints = self.parent.remote_skin_joints
                assert parent_remote_skin_joints, (
                    'Expected parent_remote_skin_joints, got: '
                    f'{parent_remote_skin_joints}')
                last_parent_remote_skin_joint = parent_remote_skin_joints[-1]
                LOGGER.info(f'self.limb: {self.limb}\'s parent ('
                            f'{self.parent}) is remote. Parenting '
                            f'orig_null to: {last_parent_remote_skin_joint}.')
                pm.parent(orig_null, last_parent_remote_skin_joint)
            else:
                raise RuntimeError('Unable to identify a proper parent for '
                                   f'orig_null: {orig_null}.')

        if parent_limb_hook:
            if parent_limb_hook == parent_tip_joint:
                assert fk_anim, f'Expected fk_anim, got: {fk_anim}'
                assert parent_limb_hook, (f'Expected parent_limb_hook, got: '
                                          f'{parent_limb_hook}')
                self._constrain_transforms(fk_anim, parent_limb_hook)
                self._connect_scales(fk_anim, parent_limb_hook)

    @staticmethod
    def _connect_fk_chain_connected_nulls(anim_null, connected_null):
        LOGGER.info(f'Connecting anim_null: {anim_null} to connected_null: '
                    f'{connected_null}...')
        anim_null.t.connect(connected_null.t)
        anim_null.r.connect(connected_null.r)
        anim_null.s.connect(connected_null.s)

    def _connect_fk_controller(self, fk_anim, joint, i=0):
        orig_null, connected_skin_null = self._get_orig_and_connected_nulls(
                joint, i)
        if i == 0:
            self._constraint_parent_tip_joint(joint, orig_null, fk_anim)

        assert fk_anim, f'Expected fk_controller, got: {fk_anim}'
        assert joint, f'Expected joint, got: {joint}'

        self._constrain_transforms(fk_anim, joint)
        self._connect_scales(fk_anim, joint)
        connected_anim_nulls = self.limb.fk_chain_connected_anim_nulls
        if self.limb.rig_mode_is_connection and connected_anim_nulls:
            self._connect_fk_chain_connected_nulls(connected_anim_nulls[i],
                                                   connected_skin_null)

    def _connect_fk_controllers(self):
        """
        Connect each fk controller either to corresponding skin_joint,
        if not already receiving connections, or to corresponding fk_joint (
        may occur if IK Rig has been built).
        Raises:
            RuntimeError: if no target can be identified for a particular
            fk_controller.
        """
        fk_joints = self.limb.fk_joints
        skin_joints = self.limb.skin_joints
        remote_skin_joints = self.limb.remote_skin_joints
        rig_mode = self.limb.rig_mode
        anims = self.limb.fk_anims

        # joints
        if fk_joints:
            joints = fk_joints
        elif skin_joints:
            joints = skin_joints
        elif remote_skin_joints:
            assert rig_mode == RigMode.CONNECTION, (
                f'Expected RigMode connection, got: {rig_mode}')
            joints = remote_skin_joints
        else:
            raise RuntimeError('Expected joints, got None.')

        # anims
        if not anims:
            raise NoAnimsError(f'Expected anims, got: {anims}')

        # connect
        for i, (fk_anim, joint) in enumerate(zip(anims, joints)):
            self._connect_fk_controller(fk_anim, joint, i)

    def _check_limb_geometries(self):
        check_skinnable_geometries(self.limb_geometries)
    # endregion
