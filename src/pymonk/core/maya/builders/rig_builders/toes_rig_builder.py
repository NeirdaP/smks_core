from smks_core.src.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute


class ToesRigBuilder(IkRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """

    # def _create_sc_ik_handles(self):
    #     """
    #     Create an ikHandle on self.ik_joints
    #     """
    #     joints = list(self.skin_joints)
    #     try:
    #         if self.tip_joint:
    #             joints.append(self.tip_joint)
    #     except pm.MayaAttributeError as e:
    #         LOGGER.warning(str(e))
    #     joints_amount = len(joints)
    #     if joints_amount == 1:
    #         raise JointChainTooShortError(f'Expecting at least 2 joints to '
    #                                       f'create an Ik SC Solver, got '
    #                                       f'{joints_amount}.')
    #     # create the IK
    #     solver = 'ikSCsolver'
    #
    #     for start_jnt, end_jnt in zip(self.ik_joints, self.ik_joints[1:]):
    #         pass
    #     name = self.limb.naming.get_name('ikHandle', extra_part=)
    #     LOGGER.info(f'pm.ikHandle(sj={self.skin_joints[0]}, '
    #                 f'ee={self.skin_joints[-1]}, solver={solver}, '
    #                 f'n=\'{name}\')')
    #     self.ik_handle, effector = pm.ikHandle(sj=joints[0], ee=joints[-1],
    #                                            solver=solver, n=name)
    #     pm.hide(self.ik_handle)
    #     self.pymel_limbs.connect_multi_element(self.ik_handle, SYSTEM_NODES)

    # Public instance methods
    @log_build
    def build(self):
        """
        create the whole rig of this limbs
        """
        # self._pre_build()

        self._init_attributes()
        self._create_groups()
        self._create_tip_joint()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)
        self._create_ik_handle()
        self._create_reverse_ik_tip_anim()
        self._blend_joint_chains()
        self._parent_ik_parent_limb_ik_handles()
        self._rig_visibility()
        self._connect_ik_state()

        disconnect_inverse_scales(self.limb.fk_joints)
        disconnect_inverse_scales(self.limb.ik_joints)
        disconnect_inverse_scales(self.limb.extended_skin_joints)

        # self._create_children_controllers_anchor()
        self._create_or_update_limb_anim_set(
            anim_type_attributes=(LimbAttribute.IK_ANIMS,))
        # self._post_build()
