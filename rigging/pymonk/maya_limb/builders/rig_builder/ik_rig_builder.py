import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.maya.xforms import get_distance_between_items

from smks_core.rigging import constraint_switch
from smks_core.rigging import create
from smks_core.rigging import rig_tools
from smks_core.rigging.display import set_auto_color

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRigError
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from .fk_rig_builder import FkRigBuilder


class IkRigBuilder(FkRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(IkRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _link_ikfk_from_parent(self, is_mirror=False):
        if is_mirror:
            parent_ik_attr = self.parent_pymel_limb.get_ik_mirror()
            ik_attr = AttributesEnum.IK_MIRROR
            fk_attr = AttributesEnum.FK_MIRROR
        else:
            parent_ik_attr = self.parent_pymel_limb.get_ik()
            ik_attr = AttributesEnum.IK
            fk_attr = AttributesEnum.FK
        if parent_ik_attr is not None:
            pm.addAttr(self.pymel_limb, ln=ik_attr)
            pm.addAttr(self.pymel_limb, ln=fk_attr)
            pm.connectAttr('{}.{}'.format(self.parent_pymel_limb, ik_attr),
                           '{}.{}'.format(self.pymel_limb, ik_attr))
            pm.connectAttr('{}.{}'.format(self.parent_pymel_limb, fk_attr),
                           '{}.{}'.format(self.pymel_limb, fk_attr))

    def _create_ik_controllers(self, ik_chain, ik_handle, pv_loc,
                               is_mirror=False):
        if is_mirror:
            ctrl_attr = AttributesEnum.CONTROLLERS_MIRROR_IK
            ik_attr = AttributesEnum.IK_MIRROR
        else:
            ctrl_attr = AttributesEnum.CONTROLLERS_IK
            ik_attr = AttributesEnum.IK

        pm.addAttr(self.pymel_limb, ln=ctrl_attr, multi=True)

        pv_ctrl_name = ik_chain[-1].replace('_jnt', '_elbow')
        pv_ctrl = create.controller(core_name=pv_ctrl_name, line_width=2,
                                    shape_preset='Sphere')
        set_auto_color([pv_ctrl])
        pm.xform(pv_ctrl, ws=True,
                 matrix=pm.xform(pv_loc, q=True, ws=True,
                                 matrix=True))
        pv_null = rig_tools.add_null(pv_ctrl)
        pm.poleVectorConstraint(pv_ctrl, ik_handle)
        self.pymel_limb.connect_element(pv_ctrl,
                                        ctrl_attr)
        self.pymel_limb.connect_element(pv_null,
                                        AttributesEnum.SYSTEM_NODES)

        ctrl_name = ik_chain[-1].replace('_jnt', '')
        ctrl = create.controller(core_name=ctrl_name, line_width=2,
                                 shape_preset='Square')
        set_auto_color([ctrl])
        pm.matchTransform(ctrl, ik_chain[-1], pos=True)
        pm.parent(ik_handle, ctrl)
        pm.orientConstraint(ctrl, ik_chain[-1], mo=True)
        null = rig_tools.add_null(ctrl)
        self.pymel_limb.connect_element(ctrl,
                                        ctrl_attr)
        self.pymel_limb.connect_element(null,
                                        AttributesEnum.SYSTEM_NODES)

        ik_anim_grp = pm.group(em=True, p='anim_grp', n='{}_grp'.format(ctrl))
        pm.scaleConstraint(self.pymel_limb.root.get_system_nodes()[-1],
                           ik_anim_grp)

        pm.parent(null, ik_anim_grp)
        pm.parent(pv_null, ik_anim_grp)
        pm.connectAttr('{}.{}'.format(self.pymel_limb, ik_attr),
                       '{}.visibility'.format(null))
        pm.connectAttr('{}.{}'.format(self.pymel_limb, ik_attr),
                       '{}.visibility'.format(pv_null))

        leaders_list = self._get_leaders_for_constraint_switch(
            self.pymel_limb.get_parent(), is_mirror)
        constraint_switch.constraint_switch(['parent'], leaders_list, [null],
                                            ctrl, 2)

    def _create_ik_stretch(self, ik_joints, ik_ctrl_attr, switch_ctrl,
                           grp_name, side):
        ik_ctrl = self.pymel_limb.get_connected_elements(ik_ctrl_attr)[1]
        pm.addAttr(ik_ctrl, ln='ik_stretch_on', k=True, max=1, min=0, dv=1)
        pm.addAttr(ik_ctrl, ln='pin', k=True, max=1, min=0, dv=0)
        pm.addAttr(ik_ctrl, ln='length_1', k=True, max=10, min=0.05, dv=1)
        pm.addAttr(ik_ctrl, ln='length_2', k=True, max=10, min=0.05, dv=1)

        # get default
        default_length1 = get_distance_between_items(
            ik_joints[0], ik_joints[1])
        const_default_length1 = pm.createNode(
            'floatConstant', n='{}{}_const_default_length1'.format(
                side, self.pymel_limb))
        self.pymel_limb.connect_element(const_default_length1,
                                        AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.inFloat'.format(const_default_length1), default_length1)
        scale_mult1 = pm.createNode(
            'multiplyDivide', n='{}{}_scale_mult1'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(scale_mult1,
                                        AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.outFloat'.format(const_default_length1),
                       '{}.input1X'.format(scale_mult1))
        pm.connectAttr('{}.scaleY'.format(
            self.pymel_limb.root.get_connected_elements(
                AttributesEnum.SYSTEM_NODES)[-1]),
            '{}.input2X'.format(scale_mult1))
        LOGGER.info('*** ik_joints : {}'.format(ik_joints))
        default_length2 = get_distance_between_items(
            ik_joints[1], ik_joints[2])
        const_default_length2 = pm.createNode(
            'floatConstant', n='{}{}_const_default_length2'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(const_default_length2,
                                        AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.inFloat'.format(const_default_length2), default_length2)
        scale_mult2 = pm.createNode(
            'multiplyDivide', n='{}{}_scale_mult2'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(scale_mult2,
                                        AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.outFloat'.format(const_default_length2),
                       '{}.input1X'.format(scale_mult2))
        pm.connectAttr('{}.scaleY'.format(
            self.pymel_limb.root.get_connected_elements(
                AttributesEnum.SYSTEM_NODES)[-1]),
            '{}.input2X'.format(scale_mult2))

        default_total_length = pm.createNode(
            'plusMinusAverage', n='{}{}_default_total_length'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(default_total_length,
                                        AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.outputX'.format(scale_mult1),
                       '{}.input1D[0]'.format(default_total_length))
        pm.connectAttr('{}.outputX'.format(scale_mult2),
                       '{}.input1D[1]'.format(default_total_length))

        # get distance between first and last joint
        dist = pm.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 1))
        self.pymel_limb.connect_element(dist,
                                        AttributesEnum.SYSTEM_NODES)
        dist_loc1 = pm.listConnections('{}.startPoint'.format(dist),
                                       d=False, s=True)[0]
        self.pymel_limb.connect_element(dist_loc1,
                                        AttributesEnum.SYSTEM_NODES)
        dist_loc2 = pm.listConnections('{}.endPoint'.format(dist),
                                       d=False, s=True)[0]
        self.pymel_limb.connect_element(dist_loc2,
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
        self.pymel_limb.connect_element(pv_dist1,
                                        AttributesEnum.SYSTEM_NODES)
        pm.parent(pv_dist1, grp_name)
        pv_dist1_loc1 = pm.listConnections('{}.startPoint'.format(pv_dist1),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_element(pv_dist1_loc1,
                                        AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist1_loc1, ws=True, matrix=pm.xform(dist_loc1, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist1_loc1, grp_name)
        pm.parentConstraint(dist_loc1, pv_dist1_loc1)

        pv_dist1_loc2 = pm.listConnections('{}.endPoint'.format(pv_dist1),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_element(pv_dist1_loc2,
                                        AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist1_loc2, ws=True, matrix=pm.xform(pv_ctrl, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist1_loc2, grp_name)
        pm.parentConstraint(pv_ctrl, pv_dist1_loc2)
        ratio_pv1_div = pm.createNode(
            'multiplyDivide', n='{}{}_ratio_pv1_div'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(ratio_pv1_div,
                                        AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(ratio_pv1_div), 2)
        pm.connectAttr('{}.distance'.format(pv_dist1),
                       '{}.input1X'.format(ratio_pv1_div))
        pm.connectAttr('{}.outputX'.format(scale_mult1),
                       '{}.input2X'.format(ratio_pv1_div))

        pv_dist2 = pm.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 1))
        self.pymel_limb.connect_element(pv_dist2,
                                        AttributesEnum.SYSTEM_NODES)
        pm.parent(pv_dist2, grp_name)
        pv_dist2_loc1 = pm.listConnections('{}.startPoint'.format(pv_dist2),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_element(pv_dist2_loc1,
                                        AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist2_loc1, ws=True, matrix=pm.xform(pv_ctrl, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist2_loc1, grp_name)
        pm.parentConstraint(pv_ctrl, pv_dist2_loc1)

        pv_dist2_loc2 = pm.listConnections('{}.endPoint'.format(pv_dist2),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_element(pv_dist2_loc2,
                                        AttributesEnum.SYSTEM_NODES)
        pm.xform(pv_dist2_loc2, ws=True, matrix=pm.xform(dist_loc2, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist2_loc2, grp_name)
        pm.parentConstraint(dist_loc2, pv_dist2_loc2)
        ratio_pv2_div = pm.createNode(
            'multiplyDivide', n='{}{}_ratio_pv2_div'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(ratio_pv2_div,
                                        AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(ratio_pv2_div), 2)
        pm.connectAttr('{}.distance'.format(pv_dist2),
                       '{}.input1X'.format(ratio_pv2_div))
        pm.connectAttr('{}.outputX'.format(scale_mult2),
                       '{}.input2X'.format(ratio_pv2_div))

        # math nodes for stretch
        stretch_cnd = pm.createNode(
            'condition', n='{}{}_stretch_cnd'.format(side,
                                                     self.pymel_limb.label))
        self.pymel_limb.connect_element(stretch_cnd,
                                        AttributesEnum.SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(stretch_cnd), 2)
        pm.setAttr('{}.secondTerm'.format(stretch_cnd), 1)
        stretch_attr_cnd = pm.createNode(
            'condition', n='{}{}_stretch_attr_cnd'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(stretch_attr_cnd,
                                        AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.ik_stretch_on'.format(ik_ctrl),
                       '{}.firstTerm'.format(stretch_attr_cnd))
        pm.setAttr('{}.secondTerm'.format(stretch_attr_cnd), 1)
        ratio_div = pm.createNode(
            'multiplyDivide', n='{}{}_ratio_div'.format(side,
                                                        self.pymel_limb.label))
        self.pymel_limb.connect_element(ratio_div,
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
            'multiplyDivide', n='{}{}_length1_mult'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(length1_mult,
                                        AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.length_1'.format(ik_ctrl),
                       '{}.input1X'.format(length1_mult))
        pm.connectAttr('{}.outColorR'.format(stretch_attr_cnd),
                       '{}.input2X'.format(length1_mult))
        length1_total_blend = pm.createNode(
            'blendColors', n='{}{}_length1_total_blend'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(length1_total_blend,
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
            'multiplyDivide', n='{}{}_length2_mult'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(length2_mult,
                                        AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.length_2'.format(ik_ctrl),
                       '{}.input1X'.format(length2_mult))
        pm.connectAttr('{}.outColorR'.format(stretch_attr_cnd),
                       '{}.input2X'.format(length2_mult))
        length2_total_blend = pm.createNode(
            'blendColors', n='{}{}_length2_total_blend'.format(
                side, self.pymel_limb.label))
        self.pymel_limb.connect_element(length2_total_blend,
                                        AttributesEnum.SYSTEM_NODES)
        pm.connectAttr('{}.pin'.format(ik_ctrl),
                       '{}.blender'.format(length2_total_blend))
        pm.connectAttr('{}.outputX'.format(ratio_pv2_div),
                       '{}.color1R'.format(length2_total_blend))
        pm.connectAttr('{}.outputX'.format(length2_mult),
                       '{}.color2R'.format(length2_total_blend))
        pm.connectAttr('{}.outputR'.format(length2_total_blend),
                       '{}.scaleX'.format(ik_joints[1]))

    def _create_ik_fk(self, is_mirror=False):
        # create IK and FK joints
        if is_mirror:
            pm.addAttr(self.pymel_limb, ln=AttributesEnum.SYSTEM_NODES_MIRROR,
                       multi=True)
            skin_joints = self.pymel_limb.get_skin_joints_mirror()
            side = 'r_'
            ik_jnt_attr = AttributesEnum.IK_JOINTS_MIRROR
            ik_snap_attr = AttributesEnum.IK_SNAP_MIRROR
            ik_attr = AttributesEnum.IK_MIRROR
            fk_attr = AttributesEnum.FK_MIRROR
            ik_ctrl_attr = AttributesEnum.CONTROLLERS_MIRROR_IK
            sys_attr = AttributesEnum.SYSTEM_NODES_MIRROR
        else:
            skin_joints = self.pymel_limb.get_skin_joints()
            side = 'l_'
            ik_jnt_attr = AttributesEnum.IK_JOINTS
            ik_snap_attr = AttributesEnum.IK_SNAP
            ik_attr = AttributesEnum.IK
            fk_attr = AttributesEnum.FK
            ik_ctrl_attr = AttributesEnum.CONTROLLERS_IK
            sys_attr = AttributesEnum.SYSTEM_NODES

        pm.addAttr(self.pymel_limb, ln=ik_jnt_attr, multi=True)
        pm.addAttr(self.pymel_limb, ln=ik_snap_attr, multi=True)
        pm.addAttr(self.pymel_limb, ln=ik_attr)
        pm.addAttr(self.pymel_limb, ln=fk_attr)

        grp_name = '{}{}_system_grp'.format(side, self.pymel_limb.label)
        pm.group(em=True, n=grp_name,
                 parent=self.pymel_limb.root.get_system_nodes()[1])

        # setting the ik_fk_switch ctrl with its attributes
        switch_ctrl_name = '{}{}_ikfk_switch'.format(side,
                                                     self.pymel_limb.label)
        switch_ctrl = create.controller(core_name=switch_ctrl_name,
                                        shape_preset='Square', line_width=2)
        set_auto_color([switch_ctrl])

        pm.xform(switch_ctrl, ws=True, matrix=pm.xform(skin_joints[0], q=True,
                                                       ws=True, matrix=True))
        switch_null = rig_tools.add_null(switch_ctrl)
        for attr in pm.listAttr(switch_ctrl, k=True):
            pm.setAttr('{}.{}'.format(switch_ctrl, attr), cb=False, l=True)
        if is_mirror:
            pm.addAttr(self.pymel_limb, ln=AttributesEnum.CONTROLLERS_MIRROR,
                       multi=True)
            self.pymel_limb.connect_element(switch_ctrl,
                                            AttributesEnum.CONTROLLERS_MIRROR)
        else:
            self.pymel_limb.connect_element(switch_ctrl,
                                            AttributesEnum.CONTROLLERS)
        self.pymel_limb.connect_element(switch_null, sys_attr)
        pm.addAttr(switch_ctrl, longName='ik', type='double', k=1, min=0, max=1)
        pm.addAttr(switch_ctrl, longName='fk', type='double', k=1, min=0, max=1)
        mult_div = pm.createNode('multiplyDivide',
                                 n='{}{}_mult_div'.format(
                                     side, self.pymel_limb.label))
        self.pymel_limb.connect_element(mult_div, sys_attr)
        pm.connectAttr('{}.ik'.format(switch_ctrl),
                       '{}.input1X'.format(mult_div))
        mult_div.input2X.set(-1)
        add_node = pm.createNode('addDoubleLinear',
                                 n='{}{}_add_node'.format(
                                     side, self.pymel_limb.label))
        self.pymel_limb.connect_element(add_node, sys_attr)
        pm.setAttr('{}.input1'.format(add_node), 1)
        pm.connectAttr('{}.outputX'.format(mult_div),
                       '{}.input2'.format(add_node))
        pm.connectAttr('{}.output'.format(add_node),
                       '{}.fk'.format(switch_ctrl))

        parent_pymel_limb = self.pymel_limb.get_parent()
        LOGGER.info('parent_pymel_limb: {}'.format(parent_pymel_limb))
        pm.parent(switch_null, parent_pymel_limb.get_controllers()[-1])
        if is_mirror and self.parent_pymel_limb.get_side_name() == \
                PymonkEnum.LEFT:
            pm.parent(
                switch_null, parent_pymel_limb.get_controllers_mirror()[-1])
        else:
            pm.parent(switch_null, parent_pymel_limb.get_controllers()[-1])

        pm.connectAttr('{}.ik'.format(switch_ctrl),
                       '{}.{}'.format(self.pymel_limb, ik_attr))
        pm.connectAttr('{}.fk'.format(switch_ctrl),
                       '{}.{}'.format(self.pymel_limb, fk_attr))

        # create the FK chain
        fk_name = skin_joints[0].replace('_skin', '_fk_jnt')
        first_fk_joint = pm.duplicate(skin_joints[0], n=fk_name)
        pm.hide(first_fk_joint)
        fk_joints = pm.listRelatives(first_fk_joint[0], ad=True)
        fk_joints.extend(first_fk_joint)
        fk_joints.reverse()

        for fk_joint_name in fk_joints:
            pm.rename(fk_joint_name, fk_joint_name.replace('_skin', '_fk_jnt'))
            fk_joint = pm.PyNode(fk_joint_name)
            self.pymel_limb.connect_element(fk_joint,
                                            AttributesEnum.SYSTEM_NODES)
        self._create_controllers(is_mirror=is_mirror, ik_fk=True,
                                 joints=fk_joints)

        fk_loc = pm.spaceLocator(n='{}{}_loc'.format(side,
                                                     self.pymel_limb.label))
        fk_pv_loc = pm.spaceLocator(n='{}{}_pv_loc'.format(
            side, self.pymel_limb.label))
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
        self.pymel_limb.connect_element(fk_loc,
                                        AttributesEnum.SYSTEM_NODES)
        self.pymel_limb.connect_element(fk_pv_loc, ik_snap_attr)

        if is_mirror:
            last_fk_ctrl = self.pymel_limb.get_fk_controllers_mirror()[-1]
        else:
            last_fk_ctrl = self.pymel_limb.get_fk_controllers()[-1]

        ik_snap_grp = pm.group(n='{}{}ik_snap_grp'.format(
            side, self.pymel_limb.label), em=True)
        pm.matchTransform(ik_snap_grp, last_fk_ctrl, pos=True)
        pm.parent(ik_snap_grp, last_fk_ctrl)
        self.pymel_limb.connect_element(ik_snap_grp, ik_snap_attr)

        # create the IK chain
        ik_name = skin_joints[0].replace('_skin', '_ik_jnt')
        first_ik_joint = pm.duplicate(skin_joints[0], n=ik_name)
        pm.hide(first_ik_joint)
        ik_joints = pm.listRelatives(first_ik_joint[0], ad=True)
        ik_joints.extend(first_ik_joint)
        ik_joints.reverse()

        for ik_joint_name in ik_joints:
            ik_joint = pm.PyNode(ik_joint_name)
            self.pymel_limb.connect_element(ik_joint, ik_jnt_attr)
            pm.rename(ik_joint_name, ik_joint_name.replace('_skin', '_ik_jnt'))

        ik_handle = pm.ikHandle(sj=ik_joints[0], ee=ik_joints[-1],
                                n='{}{}_ikHandle'.format(
                                    side, self.pymel_limb.name()))
        pm.hide(ik_handle)

        self.pymel_limb.connect_element(ik_handle[0],
                                        AttributesEnum.SYSTEM_NODES)

        self._create_ik_controllers(ik_joints, ik_handle[0], fk_pv_loc,
                                    is_mirror=is_mirror)

        # constraint the skin chan to the new chains
        for i in range(0, len(skin_joints)):
            constr = pm.parentConstraint(fk_joints[i], skin_joints[i])
            last_attr = pm.listAttr(constr)[-1]
            pm.connectAttr('{}.fk'.format(switch_ctrl),
                           '{}.{}'.format(constr, last_attr))
            pm.parentConstraint(ik_joints[i], skin_joints[i])
            last_attr = pm.listAttr(constr)[-1]
            pm.connectAttr('{}.ik'.format(switch_ctrl),
                           '{}.{}'.format(constr, last_attr))

        pm.parent(fk_joints[0], grp_name)
        pm.parent(ik_joints[0], grp_name)
        ik_jnts_null = rig_tools.add_null(ik_joints[0])
        pm.scaleConstraint(self.pymel_limb.root.get_system_nodes()[-1],
                           ik_jnts_null)
        pm.parentConstraint(switch_ctrl, ik_joints[0])
        pm.parent(fk_loc, grp_name)

        self._create_ik_stretch(ik_joints, ik_ctrl_attr, switch_ctrl, grp_name,
                                side)

        last_jnt_name = skin_joints[-1].replace('_skin', '_end_jnt')
        pm.rename(skin_joints[-1], last_jnt_name)

    def _create_rig(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        super(IkRigBuilder, self)._create_rig()
        if self.limb_type not in (PymonkEnum.ROOT, PymonkEnum.SOLE):
            if self.ik_fk == 1:
                self._create_ik_fk()
            else:
                if self.limb_type in (PymonkEnum.TOES, PymonkEnum.FOOT):
                    self._link_ikfk_from_parent()

    def create(self):
        if not self.pymel_limb.get_guides():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise MissingGuidesError(
                'No guides exist for this limb, please create them first.')
        # Check if some skin_joints connected to pymel_limb already exist
        if self.pymel_limb.get_skin_joints():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingRigError(
                'Some joints already exist for Limb {}'.format(self.limb_name))

        self._create_rig()
        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)
        return
