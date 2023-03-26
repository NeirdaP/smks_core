import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.utils.maya.attributes import add_attr

from smks_core.utils.maya.xforms import get_distance_between_items

from smks_core.rigging import constraint_switch
from smks_core.rigging import create
from smks_core.rigging import rig_tools

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder import \
    BaseRigBuilder


class IkRigBuilder(BaseRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(IkRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _link_ikfk_from_parent(self):
        """
        Connect ik-fk attribute in order to inherit ik-fk state from parent
        """
        try:
            parent_ik_attr = self.parent_pymel_limb.get_ik()
            for attr in (AttributesEnum.IK, AttributesEnum.FK):
                pm.addAttr(self.pymel_limb, ln=attr)
                pm.connectAttr(f'{self.parent_pymel_limb}.{attr}',
                               f'{self.pymel_limb}.{attr}')
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))
            return

    @property
    def skin_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.SKIN_JOINTS)

    @property
    def fk_joints(self):
        return self.pymel_limb.get_connected_elements(AttributesEnum.FK_JOINTS)

    @property
    def ik_joints(self):
        return self.pymel_limb.get_connected_elements(AttributesEnum.IK_JOINTS)

    @property
    def ik_controller(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.IK_CONTROLLERS)

    @property
    def ik_snaps(self):
        return self.pymel_limb.get_connected_elements(AttributesEnum.IK_SNAP)

    def _create_fk_joints(self):
        parent = None
        for i, joint in enumerate(self.skin_joints):
            matrix = pm.xform(joint, q=True, ws=True, matrix=True)
            parent = self._create_fk_joint(name=str(i), parent=parent,
                                           matrix=matrix)

    def _create_ik_joints(self):
        parent = None
        for i, joint in enumerate(self.skin_joints):
            matrix = pm.xform(joint, q=True, ws=True, matrix=True)
            parent = self._create_ik_joint(name=str(i), parent=parent,
                                           matrix=matrix)

    def _create_ik_pv(self):
        """
        Create an ik pole vector controller base on FK PoleVector (self.fk_pv).
        """
        matrix = pm.xform(self.fk_pv, q=True, ws=True, matrix=True)
        pv_null = self._create_null(name='pv', matrix=matrix,
                                    parent=self.ik_anim_grp)
        self.pv_anim = self._create_ik_controller(name='pv',
                                                  matrix=matrix,
                                                  parent=pv_null,
                                                  shape_preset='Sphere')
        pm.poleVectorConstraint(self.pv_anim, self.ik_handle)

    def _create_handle_controller(self):
        """
        Create a controller to drive the ikHandle.
        """
        matrix = pm.xform(self.ik_handle, q=True, ws=True, matrix=True)
        ik_anim_null = self._create_null(name='ik', matrix=matrix,
                                         parent=self.ik_anim_grp)
        self.ik_anim = self._create_ik_controller(name='ik', matrix=matrix,
                                                  parent=ik_anim_null,
                                                  shape_preset='Square')
        pm.pointconstraint(self.ik_anim, self.ik_handle)

    def _create_ik_controllers(self):
        """
        Create all ik controllers for the limb
        """
        self._create_ik_pv()
        self._create_handle_controller()

        pm.connectAttr(self.ik_attr, null.visibility)
        pm.connectAttr(self.ik_attr, pv_null.visibility)

        leaders_list = self._get_leaders_for_constraint_switch(
            self.pymel_limb.get_parent())
        constraint_switch.constraint_switch(['parent'], leaders_list, [null],
                                            ctrl, 2)

    def _create_ik_stretch(self, ik_joints, ik_ctrl_attr, switch_ctrl,
                           grp_name):
        ik_ctrl = self.pymel_limb.get_connected_elements(ik_ctrl_attr)[1]
        pm.addAttr(ik_ctrl, ln='ik_stretch_on', k=True, max=1, min=0, dv=1)
        pm.addAttr(ik_ctrl, ln='pin', k=True, max=1, min=0, dv=0)
        pm.addAttr(ik_ctrl, ln='length_1', k=True, max=10, min=0.05, dv=1)
        pm.addAttr(ik_ctrl, ln='length_2', k=True, max=10, min=0.05, dv=1)

        # get default
        default_length1 = get_distance_between_items(
            ik_joints[0], ik_joints[1])
        const_default_length1 = pm.createNode(
            'floatConstant', n='{}_const_default_length1'.format(
                self.pymel_limb))
        self.pymel_limb.connect_multi_element(const_default_length1,
                                              AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.inFloat'.format(const_default_length1), default_length1)
        scale_mult1 = pm.createNode(
            'multiplyDivide', n='{}_scale_mult1'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(scale_mult1,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.outFloat'.format(const_default_length1),
                       '{}.input1X'.format(scale_mult1))
        pm.connectAttr('{}.scaleY'.format(
            self.pymel_limb.root.get_connected_elements(
                AttributesEnum.SYSTEM_NODES)[-1]),
            '{}.input2X'.format(scale_mult1))
        default_length2 = get_distance_between_items(
            ik_joints[1], ik_joints[2])
        const_default_length2 = pm.createNode(
            'floatConstant', n='{}_const_default_length2'.format(
                self.pymel_limb))
        self.pymel_limb.connect_multi_element(const_default_length2,
                                              AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.inFloat'.format(const_default_length2), default_length2)
        scale_mult2 = pm.createNode(
            'multiplyDivide', n='{}_scale_mult2'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(scale_mult2,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.outFloat'.format(const_default_length2),
                       '{}.input1X'.format(scale_mult2))
        pm.connectAttr('{}.scaleY'.format(
            self.pymel_limb.root.get_connected_elements(
                AttributesEnum.SYSTEM_NODES)[-1]),
            '{}.input2X'.format(scale_mult2))

        default_total_length = pm.createNode(
            'plusMinusAverage', n='{}_default_total_length'.format(
                self.pymel_limb))
        self.pymel_limb.connect_multi_element(default_total_length,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.outputX'.format(scale_mult1),
                       '{}.input1D[0]'.format(default_total_length))
        pm.connectAttr('{}.outputX'.format(scale_mult2),
                       '{}.input1D[1]'.format(default_total_length))

        # get distance between first and last joint
        dist = pm.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 1))
        self.pymel_limb.connect_multi_element(dist,
                                              AttributesEnum.SYSTEM_NODES)
        dist_loc1 = pm.listConnections('{}.startPoint'.format(dist),
                                       d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(dist_loc1,
                                              AttributesEnum.SYSTEM_NODES)
        dist_loc2 = pm.listConnections('{}.endPoint'.format(dist),
                                       d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(dist_loc2,
                                              AttributesEnum.SYSTEM_NODES)

        pm.parent(dist, grp_name)
        pm.parent(dist_loc1, grp_name)
        pm.parent(dist_loc2, grp_name)
        pm.xform(dist_loc1, ws=True, matrix=pm.xform(ik_joints[0], q=True,
                                                     ws=True, matrix=True))
        pm.xform(dist_loc2, ws=True, matrix=pm.xform(ik_joints[-1], q=True,
                                                     ws=True, matrix=True))
        pm.parentConstraint(switch_ctrl, dist_loc1)
        pm.parentConstraint(
            self.pymel_limb.get_connected_elements(ik_ctrl_attr)[1], dist_loc2)

        # elements for pin
        pv_ctrl = self.pymel_limb.get_connected_elements(ik_ctrl_attr)[0]
        pv_dist1 = pm.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 1))
        self.pymel_limb.connect_multi_element(pv_dist1,
                                              AttributesEnum.SYSTEM_NODES)
        pm.parent(pv_dist1, grp_name)
        pv_dist1_loc1 = pm.listConnections('{}.startPoint'.format(pv_dist1),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist1_loc1,
                                              AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist1_loc1, ws=True, matrix=pm.xform(dist_loc1, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist1_loc1, grp_name)
        pm.parentConstraint(dist_loc1, pv_dist1_loc1)

        pv_dist1_loc2 = pm.listConnections('{}.endPoint'.format(pv_dist1),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist1_loc2,
                                              AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist1_loc2, ws=True, matrix=pm.xform(pv_ctrl, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist1_loc2, grp_name)
        pm.parentConstraint(pv_ctrl, pv_dist1_loc2)
        ratio_pv1_div = pm.createNode(
            'multiplyDivide', n='{}_ratio_pv1_div'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(ratio_pv1_div,
                                              AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(ratio_pv1_div), 2)
        pm.connectAttr('{}.distance'.format(pv_dist1),
                       '{}.input1X'.format(ratio_pv1_div))
        pm.connectAttr('{}.outputX'.format(scale_mult1),
                       '{}.input2X'.format(ratio_pv1_div))

        pv_dist2 = pm.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 1))
        self.pymel_limb.connect_multi_element(pv_dist2,
                                              AttributesEnum.SYSTEM_NODES)
        pm.parent(pv_dist2, grp_name)
        pv_dist2_loc1 = pm.listConnections('{}.startPoint'.format(pv_dist2),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist2_loc1,
                                              AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist2_loc1, ws=True, matrix=pm.xform(pv_ctrl, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist2_loc1, grp_name)
        pm.parentConstraint(pv_ctrl, pv_dist2_loc1)

        pv_dist2_loc2 = pm.listConnections('{}.endPoint'.format(pv_dist2),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist2_loc2,
                                              AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist2_loc2, ws=True, matrix=pm.xform(dist_loc2, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist2_loc2, grp_name)
        pm.parentConstraint(dist_loc2, pv_dist2_loc2)
        ratio_pv2_div = pm.createNode(
            'multiplyDivide', n='{}_ratio_pv2_div'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(ratio_pv2_div,
                                              AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(ratio_pv2_div), 2)
        pm.connectAttr('{}.distance'.format(pv_dist2),
                       '{}.input1X'.format(ratio_pv2_div))
        pm.connectAttr('{}.outputX'.format(scale_mult2),
                       '{}.input2X'.format(ratio_pv2_div))

        # math nodes for stretch
        stretch_cnd = pm.createNode(
            'condition', n='{}_stretch_cnd'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(stretch_cnd,
                                              AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(stretch_cnd), 2)
        pm.setAttr('{}.secondTerm'.format(stretch_cnd), 1)
        stretch_attr_cnd = pm.createNode(
            'condition', n='{}_stretch_attr_cnd'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(stretch_attr_cnd,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.ik_stretch_on'.format(ik_ctrl),
                       '{}.firstTerm'.format(stretch_attr_cnd))
        pm.setAttr('{}.secondTerm'.format(stretch_attr_cnd), 1)
        ratio_div = pm.createNode(
            'multiplyDivide', n='{}_ratio_div'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(ratio_div,
                                              AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(ratio_div), 2)
        pm.connectAttr('{}.distance'.format(dist),
                       '{}.input1X'.format(ratio_div))
        pm.connectAttr('{}.output1D'.format(default_total_length),
                       '{}.input2X'.format(ratio_div))
        pm.connectAttr('{}.outputX'.format(ratio_div),
                       '{}.firstTerm'.format(stretch_cnd))
        pm.connectAttr('{}.outputX'.format(ratio_div),
                       '{}.colorIfTrueR'.format(stretch_cnd))
        pm.connectAttr('{}.outColorR'.format(stretch_cnd),
                       '{}.colorIfTrueR'.format(stretch_attr_cnd))
        length1_mult = pm.createNode(
            'multiplyDivide', n='{}_length1_mult'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(length1_mult,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.length_1'.format(ik_ctrl),
                       '{}.input1X'.format(length1_mult))
        pm.connectAttr('{}.outColorR'.format(stretch_attr_cnd),
                       '{}.input2X'.format(length1_mult))
        length1_total_blend = pm.createNode(
            'blendColors', n='{}_length1_total_blend'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(length1_total_blend,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.pin'.format(ik_ctrl),
                       '{}.blender'.format(length1_total_blend))
        pm.connectAttr('{}.outputX'.format(ratio_pv1_div),
                       '{}.color1R'.format(length1_total_blend))
        pm.connectAttr('{}.outputX'.format(length1_mult),
                       '{}.color2R'.format(length1_total_blend))
        pm.connectAttr('{}.outputR'.format(length1_total_blend),
                       '{}.scaleX'.format(ik_joints[0]))

        length2_mult = pm.createNode(
            'multiplyDivide', n='{}_length2_mult'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(length2_mult,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.length_2'.format(ik_ctrl),
                       '{}.input1X'.format(length2_mult))
        pm.connectAttr('{}.outColorR'.format(stretch_attr_cnd),
                       '{}.input2X'.format(length2_mult))
        length2_total_blend = pm.createNode(
            'blendColors', n='{}_length2_total_blend'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(length2_total_blend,
                                              AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.pin'.format(ik_ctrl),
                       '{}.blender'.format(length2_total_blend))
        pm.connectAttr('{}.outputX'.format(ratio_pv2_div),
                       '{}.color1R'.format(length2_total_blend))
        pm.connectAttr('{}.outputX'.format(length2_mult),
                       '{}.color2R'.format(length2_total_blend))
        pm.connectAttr('{}.outputR'.format(length2_total_blend),
                       '{}.scaleX'.format(ik_joints[1]))

    def _add_ik_attr(self):
        """
        Add an "ik" attribute to control the ik/fk switch
        """
        self.ik_attr = self.pymel_limb.add_attr('double', ln=AttributesEnum.IK,
                                                min_value=0.0, max_value=1.0)

    def _add_fk_attr(self):
        """
        Add an "fk" attribute that reverses the ik attribute
        """
        self.fk_attr = self.pymel_limb.add_attr('double', ln=AttributesEnum.FK,
                                                min_value=0.0, max_value=1.0)
        reverse = self._create_node('reverse', extra_part='ik_fk')
        pm.connectAttr(self.ik_attr, reverse.input1X)
        pm.connectAttr(reverse.outputX, self.fk_attr)

    def _create_ik_fk(self):
        # creates the basics we need for an ik fk limb, creating the chains,
        # calling the methods that creates ctrls, constraining the chains
        skin_joints = self.pymel_limb.get_skin_joints()
        ik_jnt_attr = AttributesEnum.IK_JOINTS
        ik_snap_attr = AttributesEnum.IK_SNAP
        ik_attr = AttributesEnum.IK
        fk_attr = AttributesEnum.FK
        ik_ctrl_attr = AttributesEnum.IK_CONTROLLERS
        sys_attr = AttributesEnum.SYSTEM_NODES

        pm.addAttr(self.pymel_limb, ln=ik_jnt_attr, multi=True)
        pm.addAttr(self.pymel_limb, ln=ik_snap_attr, multi=True)
        pm.addAttr(self.pymel_limb, ln=ik_attr)
        pm.addAttr(self.pymel_limb, ln=fk_attr)

        self.system_grp = self._create_group('system',
                                             parent=self.global_system_grp)
        switch_ctrl_null = self._create_null(
            'switch', parent=self.parent_controllers()[-1])
        self.switch_ctrl = self._create_controller(
            'switch', shape_preset='Square', parent=switch_ctrl_null)

        pm.xform(self.switch_ctrl, ws=True,
                 matrix=pm.xform(self.skin_joints[0], q=True, ws=True,
                                 matrix=True))
        # switch_null = rig_tools.add_null(self.switch_ctrl)
        for attr in pm.listAttr(switch_ctrl, k=True):
            pm.setAttr(f'{switch_ctrl}.{attr}', cb=False, l=True)
        self.pymel_limb.connect_multi_element(switch_ctrl,
                                              AttributesEnum.CONTROLLERS)
        self.pymel_limb.connect_multi_element(switch_null, sys_attr)
        # pm.addAttr(switch_ctrl, longName='ik', type='double', k=1, min=0, max=1)
        # pm.addAttr(switch_ctrl, longName='fk', type='double', k=1, min=0, max=1)
        # mult_div = pm.createNode('multiplyDivide',
        #                          n=f'{self.pymel_limb}_mult_div')
        # self.pymel_limb.connect_multi_element(mult_div, sys_attr)
        # pm.connectAttr(f'{switch_ctrl}.ik', f'{mult_div}.input1X')
        # mult_div.input2X.set(-1)
        # add_node = pm.createNode('addDoubleLinear',
        #                          n=f'{self.pymel_limb}_add_node')
        # self.pymel_limb.connect_multi_element(add_node, sys_attr)
        # pm.setAttr('{}.input1'.format(add_node), 1)
        # pm.connectAttr('{}.outputX'.format(mult_div),
        #                '{}.input2'.format(add_node))
        # pm.connectAttr('{}.output'.format(add_node),
        #                '{}.fk'.format(switch_ctrl))

        self._add_ik_attr()
        self._add_fk_attr()

        parent_pymel_limb = self.parent_pymel_limb
        LOGGER.info('parent_pymel_limb: {}'.format(parent_pymel_limb))
        # pm.parent(switch_null, parent_pymel_limb.get_controllers()[-1])

        pm.connectAttr('{}.ik'.format(switch_ctrl),
                       '{}.{}'.format(self.pymel_limb, ik_attr))
        pm.connectAttr('{}.fk'.format(switch_ctrl),
                       '{}.{}'.format(self.pymel_limb, fk_attr))

        # create the FK chain
        fk_name = self.base_skin_joint.replace('_skin', '_fk_jnt')
        first_fk_joint = pm.duplicate(self.base_skin_joint, n=fk_name)
        pm.hide(first_fk_joint)
        fk_joints = pm.listRelatives(first_fk_joint[0], ad=True)
        fk_joints.extend(first_fk_joint)
        fk_joints.reverse()

        for fk_joint_name in fk_joints:
            pm.rename(fk_joint_name, fk_joint_name.replace('_skin', '_fk_jnt'))
            fk_joint = pm.PyNode(fk_joint_name)
            self.pymel_limb.connect_multi_element(fk_joint,
                                                  AttributesEnum.SYSTEM_NODES)

        self._create_controllers(ik_fk=True, joints=fk_joints,
                                 core_name='{}_fk'.format(self.limb_name))

        # create the fk pole vector we use for the ik fk match

        fk_loc = pm.spaceLocator(n='{}_loc'.format(self.pymel_limb))
        fk_pv_loc = pm.spaceLocator(n='{}_pv_loc'.format(self.pymel_limb))
        pm.parent(fk_pv_loc, fk_loc)
        tx_1 = get_distance_between_items(fk_joints[0], fk_joints[1])
        tx_2 = get_distance_between_items(fk_joints[1], fk_joints[2])
        tx_sum = tx_1 + tx_2
        pc1_value = tx_1 / tx_sum
        pc2_value = tx_2 / tx_sum
        pc = pm.pointConstraint(fk_joints[0], fk_loc)
        pc1_attr = pm.listAttr(pc)[-1]
        pm.setAttr('{}.{}'.format(pc, pc1_attr), pc1_value)
        pm.pointConstraint(fk_joints[-1], fk_loc)
        pc2_attr = pm.listAttr(pc)[-1]
        pm.setAttr('{}.{}'.format(pc, pc2_attr), pc2_value)
        pm.aimConstraint(fk_joints[1], fk_loc)
        pm.setAttr('{}.translateX'.format(fk_pv_loc), abs(tx_sum))
        self.pymel_limb.connect_multi_element(fk_loc,
                                              AttributesEnum.SYSTEM_NODES)
        self.pymel_limb.connect_multi_element(fk_pv_loc, ik_snap_attr)

        last_fk_ctrl = self.pymel_limb.get_fk_controllers()[-1]

        ik_snap_grp = pm.group(n='{}ik_snap_grp'.format(self.pymel_limb),
                               em=True)
        pm.matchTransform(ik_snap_grp, last_fk_ctrl, pos=True)
        pm.parent(ik_snap_grp, last_fk_ctrl)
        self.pymel_limb.connect_multi_element(ik_snap_grp, ik_snap_attr)

        # create the IK chain
        ik_name = skin_joints[0].replace('_skin', '_ik_jnt')
        first_ik_joint = pm.duplicate(skin_joints[0], n=ik_name)
        pm.hide(first_ik_joint)
        ik_joints = pm.listRelatives(first_ik_joint[0], ad=True, type='joint')
        ik_joints.extend(first_ik_joint)
        ik_joints.reverse()

        for ik_joint_name in ik_joints:
            ik_joint = pm.PyNode(ik_joint_name)
            self.pymel_limb.connect_multi_element(ik_joint, ik_jnt_attr)
            pm.rename(ik_joint_name, ik_joint_name.replace('_skin', '_ik_jnt'))

        start_joint = ik_joints[0]
        end_joint = ik_joints[-1]

        if not isinstance(start_joint, pm.nt.Joint):
            raise TypeError('Expected a start joint, got: {}'.format(
                start_joint))
        if not isinstance(end_joint, pm.nt.Joint):
            raise TypeError('Expected an end joint, got: {}'.format(
                end_joint))

        # create the IK
        ik_handle, other_node = pm.ikHandle(sj=ik_joints[0], ee=ik_joints[-1],
                                n=self._get_name('ikHandle'))
        pm.hide(ik_handle)

        self.pymel_limb.connect_element(ik_handle, AttributesEnum.SYSTEM_NODES)

        self._create_ik_controllers(ik_joints, ik_handle[0], fk_pv_loc)

        # constraint the skin chan to the new chains
        for i in range(0, len(skin_joints)):
            constr = pm.parentConstraint(fk_joints[i], skin_joints[i])
            last_attr = pm.listAttr(constr)[-1]
            pm.connectAttr(self.fk_attr, f'{constr}.{last_attr}')
            pm.parentConstraint(ik_joints[i], skin_joints[i])
            last_attr = pm.listAttr(constr)[-1]
            pm.connectAttr(self.ik_attr, f'{constr}.{last_attr}')

        pm.parent(fk_joints[0], grp_name)
        pm.parent(ik_joints[0], grp_name)
        ik_jnts_null = rig_tools.add_null(ik_joints[0])
        pm.scaleConstraint(self.pymel_limb.root.get_system_nodes()[-1],
                           ik_jnts_null)
        pm.parentConstraint(self.switch_ctrl, ik_joints[0])
        pm.parent(fk_loc, grp_name)

        self._create_ik_stretch(ik_joints, ik_ctrl_attr, switch_ctrl, grp_name)

        last_jnt_name = skin_joints[-1].replace('_skin', '_end_jnt')
        pm.rename(skin_joints[-1], last_jnt_name)

    def _create_fk_pv(self):
        """Create a fake pole vector bound to an fk chain."""
        joints = self.fk_joints
        if len(joints) != 3:
            raise RuntimeError(f'Expected at least 3 skin joints on '
                               f'{self.pymel_limb}, got: {len(joints)}.')
        base_jnt = joints[0]
        mid_jnt = joints[1]
        tip_jnt = joints[2]
        length1 = pm.Attribute(f'{mid_jnt}.t{self.abs_aim_vector_name}').get()
        length2 = pm.Attribute(f'{tip_jnt}.t{self.abs_aim_vector_name}').get()
        # make a 3d scale vector from radius
        scale_factor = (mid_jnt.radius.get(), ) * 3

        mid_loc = self._create_locator('fk_middle', parent=self.system_grp)
        fk_pv = self._create_pole_vector('fk', parent=mid_loc)
        pm.xform(mid_loc, ws=True,
                 matrix=pm.xform(base_jnt, q=True, ws=True, matrix=True))

        pt_const = pm.pointConstraint(base_jnt, tip_jnt, mid_loc)
        weight_aliases = pm.pointConstraint(pt_const, q=True, wal=True)
        LOGGER.debug('weight_aliases:')
        for alias, weight in zip(weight_aliases, [abs(length2), abs(length1)]):
            LOGGER.debug(f'- {alias}: {weight}')
            alias.set(weight)

        pm.aimConstraint(mid_jnt, mid_loc, w=1,
                         aimVector=self.aim_vector,
                         upVector=self.up_vector,
                         worldUpType='object',
                         worldUpObject=joints[0],
                         mo=False)

        fk_pv.t.set([(length1 + length2) * _ for _ in self.aim_vector])
        for shape in fk_pv.getShapes(type='locator'):
            shape.localScale.set(*scale_factor)
        return fk_pv

    def _create_groups(self):
        self.ik_anim_grp = self._create_group(name='ik_anim',
                                              parent=self.global_anim_grp)

    def _create_rig(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        self._create_groups()
        self._create_fk_joints()
        self._create_ik_joints()
        self._create_fk_pv()
        self._create_ik_fk()

        # if self.limb_type not in (PymonkEnum.ROOT, PymonkEnum.SOLE):
        #     if self.ik_fk == 1:
        #
        #     else:
        #         if self.limb_type in (PymonkEnum.TOES, PymonkEnum.FOOT):
        #             self._link_ikfk_from_parent()

    def build(self):
        LOGGER.info('Rigging Ik...')
        self._create_rig()

    def delete(self):
        pass
