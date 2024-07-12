import pymel.core as pm
from maya import cmds

from smks_core.exceptions import RigModeError
from smks_core.logging import LOGGER
from smks_core.maya.deformers.get import check_skinnable_geometries
from smks_core.maya.rigging.enums import RigModes
from smks_core.maya.xforms.pymel import get_world_matrix

from smks_core.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.maya.deformers.skin_clusters.create import create_skin_cluster
from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)


class SkinRigBuilder(_BaseRigBuilder):
    """
    Rig builder that connects fk controllers either to their corresponding
    skin_joint (if not already receiving connections), or to their
    corresponding fk_joint (in case any other rig like IK rig would have been
    built).
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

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
                special_element=Ae.FK_CHAIN_CONNECTED_SKIN_NULLS)

    def _add_joint_null(self, joint, i: int, extra_part: str,
                        special_element=None):
        """
        Detach first fk joint from its parent.
        Returns:

        """
        LOGGER.info(f'self: {self} joint: {joint}.')
        joint_null = self._create_null(f'{i}_fk_{extra_part}',
                                       matrix=get_world_matrix(joint),
                                       parent=joint.getParent())
        if special_element:
            self.connect_multi_element(
                    joint_null, Ae.CONNECTED_NULLS,
                    element_plug_attribute_name=Ae.LIMB_PART_LABEL)
        pm.parent(joint, joint_null)
        return joint_null


    def _constrain_transforms(self, leader, follower):
        LOGGER.info(f'Creating parent constraint from leader: {leader}, '
                    f'to follower: {follower}')
        rig_mode = self.rig_mode
        LOGGER.info(f'RigMode: {rig_mode}')
        LOGGER.info(f'RigModes.PARENT_CONSTRAINT: {RigModes.PARENT_CONSTRAINT}')
        LOGGER.info(f'RigModes.CONNECTION: {RigModes.CONNECTION}')

        if self.rig_mode_is_constraint:
            LOGGER.info(f'RigMode ParentConstraint for {self}.')
            pm.parentConstraint(leader, follower)
        elif self.rig_mode_is_connection:
            LOGGER.info(f'RigMode Connection for {self}.')
            for channel in 'tr':
                for axis in 'xyz':
                    attr = f'{channel}{axis}'
                    cmds.connectAttr(f'{leader}.{attr}', f'{follower}.{attr}')
        else:
            raise RigModeError(f'Expected RigMode from {RigModes}, got: '
                               f'{rig_mode}')
        leader.sx.connect(follower.sx)
        leader.sy.connect(follower.sy)
        leader.sz.connect(follower.sz)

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
            if self.rig_mode_is_connection:
                orig_null = self._add_joint_orig_null(joint, i)
                connected_null = self._add_fk_chain_connected_skin_null(joint,
                                                                        i)
            else:
                orig_null = None
                connected_null = None
            if i == 0:
                first_joint = joint
                parent_limb_hook = first_joint.getParent()
                parent_tip_joint = self.parent.tip_joint
                if orig_null and self.is_attached_to_skeleton:
                    pm.parent(orig_null, self.global_skin_grp)
                if parent_limb_hook:
                    if parent_limb_hook == parent_tip_joint:
                        assert fk_controller, (f'Expected fk_controller, '
                                               f'got: {fk_controller}')
                        assert parent_limb_hook, (f'Expected parent_limb_hook,'
                                                  f' got: {parent_limb_hook}')

                        self._constrain_transforms(fk_controller,
                                                   parent_limb_hook)
            assert fk_controller, (f'Expected fk_controller, got:'
                                   f' {fk_controller}')
            assert joint, f'Expected joint, got: {joint}'

            self._constrain_transforms(fk_controller, joint)
            if (self.rig_mode_is_connection and
                    self.fk_chain_connected_anim_nulls):
                LOGGER.info(f'Trying to connect connected_null '
                            f'{connected_null}...')
                anim_null = self.fk_chain_connected_anim_nulls[i]
                anim_null.t.connect(connected_null.t)
                anim_null.r.connect(connected_null.r)
                anim_null.s.connect(connected_null.s)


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
