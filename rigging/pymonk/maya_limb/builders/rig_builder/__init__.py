from .sole_rig_builder import SoleRigBuilder

from smks_core.rigging import rig_tools
# import maya.cmds as cmds
import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum

from smks_core.utils.maya import bounding_boxes


class RigBuilder(SoleRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RigBuilder, self).__init__(pymel_limb, limb_settings)

    @property
    def parent_skin_joints(self):
        return self.parent_pymel_limb.get_skin_joints()

    @property
    def parent_skin_joints_mirror(self):
        return self.parent_pymel_limb.get_skin_joints_mirror()

    @property
    def parent_controllers(self):
        return self.parent_pymel_limb.get_controllers()

    @property
    def parent_controllers_mirror(self):
        return self.parent_pymel_limb.get_controllers_mirror()

    def _mirror_joints(self, suffix='skin', attr=AttributesEnum.SKIN_JOINTS):
        mirror_attr = '{}_mirror'.format(attr)
        LOGGER.info('self.pymel_limb : {}'.format(self.pymel_limb))
        LOGGER.info('mirror_attr : {}'.format(mirror_attr))
        pm.addAttr(self.pymel_limb, ln=mirror_attr, multi=True)

        # create right joints
        l_joints = self.pymel_limb.get_connected_elements(attr)
        parent_l_joints = pm.listRelatives(l_joints[0], p=True)
        pm.select(clear=True)
        tmp_jnt = pm.joint()
        pm.parent(l_joints[0], tmp_jnt)
        r_joints = pm.mirrorJoint(l_joints[0], searchReplace=('l_', 'r_'))
        pm.parent(l_joints[0], parent_l_joints)
        LOGGER.info('r_joints : {}'.format(r_joints))

        try:
            last_skin_joint_mirror = \
                self.parent_pymel_limb.get_connected_elements(
                    AttributesEnum.SKIN_JOINTS_MIRROR)[-1]
            LOGGER.warning(
                'parenting first_joint {} to last_skin_joint_mirror {}...'
                .format(r_joints[0], last_skin_joint_mirror))
            pm.parent(r_joints[0], last_skin_joint_mirror)
        except pm.MayaAttributeError as e:
            last_skin_joint = self.parent_pymel_limb.get_connected_elements(
                AttributesEnum.SKIN_JOINTS)[-1]
            LOGGER.warning(
                '{}, parenting first_joint {} to last_skin_joint {}...'
                .format(str(e), r_joints[0], last_skin_joint))
            pm.parent(r_joints[0], last_skin_joint)
        pm.delete(tmp_jnt)
        # connect every new joint to the pymel_limb
        for r_joint in r_joints:
            self.pymel_limb.connect_element(r_joint, mirror_attr)

    def _mirror_joints_with_scale(self, suffix='skin', attr=AttributesEnum.SKIN_JOINTS):
        mirror_attr = '{}_mirror'.format(attr)
        LOGGER.info('self.pymel_limb : {}'.format(self.pymel_limb))
        LOGGER.info('mirror_attr : {}'.format(mirror_attr))
        pm.addAttr(self.pymel_limb, ln=mirror_attr, multi=True)

        # create right joints
        l_joints = self.pymel_limb.get_connected_elements(attr)
        r_first_joint = pm.duplicate(l_joints[0])
        r_joints = []
        r_joints.extend(pm.listRelatives(r_first_joint[0], ad=True))
        r_joints.extend(r_first_joint)
        r_joints.reverse()
        pm.parent(r_joints[0], w=True)
        tmp_grp = pm.group(em=True)
        pm.parent(r_joints[0], tmp_grp)
        pm.setAttr('{}.scaleX'.format(tmp_grp), -1)

        if self.parent_pymel_limb.get_connected_elements(
                AttributesEnum.SKIN_JOINTS_MIRROR):
            pm.parent(r_joints[0],
                      self.parent_pymel_limb.get_connected_elements(
                          AttributesEnum.SKIN_JOINTS_MIRROR)[-1])
        else:
            pm.parent(r_joints[0],
                      self.parent_pymel_limb.get_connected_elements(
                          AttributesEnum.SKIN_JOINTS)[-1])
        pm.delete(tmp_grp)

        pm.rename(r_joints[0], r_joints[0].replace('_{}1'.format(suffix),
                                                   '_{}'.format(suffix)))
        # connect every new joint to the pymel_limb
        for r_joint_name in r_joints:
            r_joint = pm.PyNode(r_joint_name)
            self.pymel_limb.connect_element(r_joint, mirror_attr)
            pm.rename(r_joint_name, r_joint_name.replace('l_', 'r_'))

    def _create_foot_attr(self, ctrl, jnt_attr, sys_attr, side):
        rv_jnts = self.pymel_limb.get_connected_elements(jnt_attr)
        if pm.getAttr('{}.translateX'.format(rv_jnts[1])) > 0:
            bank_out_jnt = rv_jnts[1]
            bank_in_jnt = rv_jnts[2]
        else:
            bank_out_jnt = rv_jnts[2]
            bank_in_jnt = rv_jnts[1]
        heel_jnt = rv_jnts[0]
        tip_jnt = rv_jnts[3]
        toe_jnt = rv_jnts[4]
        swing_jnt = rv_jnts[6]
        toetap_jnt = rv_jnts[7]
        toe_null = rig_tools.add_null(toe_jnt)
        toe_null_null = rig_tools.add_null(toe_null)
        tip_null = rig_tools.add_null(tip_jnt)

        # foot roll
        pm.addAttr(ctrl, ln='foot_roll', k=True)
        pm.addAttr(ctrl, ln='foot_roll_angle', k=True, dv=45)

        fr_heel_cnd = pm.createNode('condition', n='{}{}_fr_heel_cnd'.format(
            side, self.pymel_limb))
        pm.setAttr('{}.operation'.format(fr_heel_cnd), 4)
        pm.setAttr('{}.colorIfFalseR'.format(fr_heel_cnd), 0)
        pm.connectAttr('{}.foot_roll'.format(ctrl),
                       '{}.firstTerm'.format(fr_heel_cnd))
        pm.connectAttr('{}.foot_roll'.format(ctrl),
                       '{}.colorIfTrueR'.format(fr_heel_cnd))
        pm.connectAttr('{}.outColorR'.format(fr_heel_cnd),
                       '{}.rotateX'.format(heel_jnt))

        fr_set_range = pm.createNode('setRange', n='{}{}_fr_set_range'.format(
            side, self.pymel_limb))
        pm.connectAttr('{}.foot_roll'.format(ctrl),
                       '{}.valueX'.format(fr_set_range))
        pm.connectAttr('{}.foot_roll_angle'.format(ctrl),
                       '{}.maxX'.format(fr_set_range))
        pm.setAttr('{}.oldMaxX'.format(fr_set_range), 50)

        const_50 = pm.createNode('floatConstant', n='{}{}_const_50'.format(
            side, self.pymel_limb))
        pm.setAttr('{}.inFloat'.format(const_50), 50)
        fr_tip_minus = pm.createNode('plusMinusAverage',
                                     n='{}{}_fr_tip_minus'.format(
                                         side, self.pymel_limb))
        pm.setAttr('{}.operation'.format(fr_tip_minus), 2)
        pm.connectAttr('{}.foot_roll'.format(ctrl),
                       '{}.input1D[0]'.format(fr_tip_minus))
        pm.connectAttr('{}.outFloat'.format(const_50),
                       '{}.input1D[1]'.format(fr_tip_minus))
        fr_tip_cnd = pm.createNode('condition',
                                   n='{}{}_fr_tip_cnd'.format(
                                       side, self.pymel_limb))
        pm.setAttr('{}.operation'.format(fr_tip_cnd), 2)
        pm.setAttr('{}.colorIfFalseR'.format(fr_tip_cnd), 0)
        pm.setAttr('{}.secondTerm'.format(fr_tip_cnd), 50)
        pm.connectAttr('{}.foot_roll'.format(ctrl),
                       '{}.firstTerm'.format(fr_tip_cnd))
        pm.connectAttr('{}.output1D'.format(fr_tip_minus),
                       '{}.colorIfTrueR'.format(fr_tip_cnd))
        pm.connectAttr('{}.outColorR'.format(fr_tip_cnd),
                       '{}.rotateX'.format(tip_jnt))
        pm.connectAttr('{}.outValueX'.format(fr_set_range),
                       '{}.colorIfFalseG'.format(fr_tip_cnd))

        fr_set_range2 = pm.createNode('setRange',
                                      n='{}{}_fr_set_range2'.format(
                                          side, self.pymel_limb))
        pm.connectAttr('{}.foot_roll'.format(ctrl),
                       '{}.valueX'.format(fr_set_range2))
        pm.setAttr('{}.oldMinX'.format(fr_set_range2), 50)
        pm.setAttr('{}.oldMaxX'.format(fr_set_range2), 100)
        pm.connectAttr('{}.foot_roll_angle'.format(ctrl),
                       '{}.minX'.format(fr_set_range2))
        pm.setAttr('{}.maxX'.format(fr_set_range2), 0)
        pm.connectAttr('{}.outValueX'.format(fr_set_range2),
                       '{}.colorIfTrueG'.format(fr_tip_cnd))
        pm.connectAttr('{}.outColorG'.format(fr_tip_cnd),
                       '{}.rotateX'.format(toe_jnt))

        # other attr
        pm.addAttr(ctrl, ln='move_heel', k=True)
        pm.connectAttr('{}.move_heel'.format(ctrl),
                       '{}.rotateX'.format(toe_null))

        pm.addAttr(ctrl, ln='tip_toe', k=True)
        pm.connectAttr('{}.tip_toe'.format(ctrl),
                       '{}.rotateX'.format(tip_null))

        pm.addAttr(ctrl, ln='toe_flex', k=True)
        pm.connectAttr('{}.toe_flex'.format(ctrl),
                       '{}.rotateY'.format(toetap_jnt))

        pm.addAttr(ctrl, ln='toe_bend', k=True)
        pm.connectAttr('{}.toe_bend'.format(ctrl),
                       '{}.rotateZ'.format(toetap_jnt))

        pm.addAttr(ctrl, ln='toe_twist', k=True)
        pm.connectAttr('{}.toe_twist'.format(ctrl),
                       '{}.rotateX'.format(toetap_jnt))

        pm.addAttr(ctrl, ln='swing', k=True)
        pm.connectAttr('{}.swing'.format(ctrl),
                       '{}.rotateY'.format(swing_jnt))

        # bank attr
        pm.addAttr(ctrl, ln='bank', k=True)
        bank_cnd = pm.createNode('condition',
                                 n='{}{}_bank_cnd'.format(
                                     side, self.pymel_limb))
        pm.setAttr('{}.operation'.format(bank_cnd), 2)
        pm.setAttr('{}.colorIfFalseR'.format(bank_cnd), 0)
        pm.connectAttr('{}.bank'.format(ctrl), '{}.firstTerm'.format(bank_cnd))
        pm.connectAttr('{}.bank'.format(ctrl),
                       '{}.colorIfFalseG'.format(bank_cnd))
        pm.connectAttr('{}.bank'.format(ctrl),
                       '{}.colorIfTrueR'.format(bank_cnd))
        pm.connectAttr('{}.outColorR'.format(bank_cnd),
                       '{}.rotateZ'.format(bank_in_jnt))
        pm.connectAttr('{}.outColorG'.format(bank_cnd),
                       '{}.rotateZ'.format(bank_out_jnt))

        # connections
        self.pymel_limb.connect_element(toe_null, sys_attr)
        self.pymel_limb.connect_element(toe_null_null, sys_attr)
        self.pymel_limb.connect_element(tip_null, sys_attr)
        self.pymel_limb.connect_element(fr_heel_cnd, sys_attr)
        self.pymel_limb.connect_element(const_50, sys_attr)
        self.pymel_limb.connect_element(fr_set_range, sys_attr)
        self.pymel_limb.connect_element(fr_set_range2, sys_attr)
        self.pymel_limb.connect_element(fr_tip_cnd, sys_attr)
        self.pymel_limb.connect_element(fr_tip_minus, sys_attr)
        self.pymel_limb.connect_element(bank_cnd, sys_attr)

    def _create_rig(self):
        super(RigBuilder, self)._create_rig()

    def create(self):
        super(RigBuilder).create()

#
# def other_facial_build(self):
#     """
#     create a facial limb with multiple segments and no blendshape ctrl
#     it uses direct connections
#     """
#
#     # get the guide nodes
#     guide_list = self.get_limb_loc_connections('guides')
#
#     previous_jnt = None
#     previous_ctrl = None
#
#     # create and place the joints on the guides positions and parent them
#     # depending on the guide order
#     for guide in guide_list:
#         cmds.select(None)
#         jnt_name = guide.replace('_loc', '_skin')
#         cmds.joint(n=jnt_name)
#         cmds.matchTransform(jnt_name, guide)
#         self.add_and_link_limb_loc_attribute(jnt_name, 'skin_joints')
#         if (previous_jnt is not None):
#             cmds.parent(jnt_name, previous_jnt)
#         previous_jnt = jnt_name
#
#     # reorient the joints
#     cmds.joint(self.get_limb_loc_connections('skin_joints')[0],
#                edit=True, oj='xzy', sao='zup', ch=True, zso=True)
#     length = len(cmds.getAttr(self.name() + '.skin_joints')[0]) - 1
#     cmds.setAttr(str(self.get_limb_loc_connections('skin_joints')[length])
#                  + '.jo', 0, 0, 0,
#                  type="double3")
#
#     joint_list = self.get_limb_loc_connections('skin_joints')
#
#     # create the controllers on the joints positions, parent them the
#     # same way and connect the joints to them
#     for joint in joint_list:
#         ctrl_name = joint.replace('_skin', '')
#         ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
#         display.set_color(ctrl, 'yellow')
#         ctrl_name = str(ctrl_name) + '_anim'
#         cmds.matchTransform(ctrl_name, joint)
#         self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')
#         if (previous_ctrl is not None):
#             cmds.parent(ctrl_name, previous_ctrl)
#         previous_ctrl = ctrl_name
#         jnt = pm.ls(joint)[0]
#         self.connect_new_limbs(jnt, ctrl)
#
#
# def facial_build(self):
#     """
#     Create a default facial limb (joint, skin ctrl, bs ctrl) depending
#     on the first guide of the limb loc
#     """
#     limb_type = cmds.getAttr(self.name() + '.limb_type')
#
#     if len(cmds.getAttr(self.name() + '.guides')[0]) > 1:
#         LOGGER.warning('a facial limb should not have more than one guide '
#                        'yet')
#
#     # get the guide nodes
#     guide = self.get_limb_loc_connections('guides')[0]
#
#     # create and place the joints on the guide position
#     cmds.select(None)
#     jnt_name = guide.replace('_loc', '_skin')
#     cmds.joint(n=jnt_name)
#     cmds.matchTransform(jnt_name, guide)
#
#     # create the controller on the joint position
#     ctrl_name = jnt_name.replace('_skin', '')
#     if limb_type == 'cheek' or limb_type == 'nostril':
#         ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
#     else:
#         ctrl = create.controller(core_name=ctrl_name, shape_preset='Square',
#                                  shape_direction=(0, 0, 1))
#     display.set_color(ctrl, 'yellow')
#     ctrl_name = str(ctrl_name) + '_anim'
#     cmds.matchTransform(ctrl_name, guide)
#
#     # create the blendshape controller on the joint position and apply
#     # all the parameters and constraints we want
#     ctrl_bs_name = jnt_name.replace('_skin', 'bs')
#     self.create_bs_ctrl(ctrl_bs_name)
#     ctrl_bs_name = str(ctrl_bs_name) + '_anim'
#     cmds.matchTransform(ctrl_bs_name, guide)
#     ctrl_bs = pm.ls(ctrl_bs_name)[0]
#     display.set_color(ctrl_bs, 'yellow')
#     rig_tools.add_cancel_null(ctrl_bs)
#     cmds.transformLimits(
#         ctrl_bs_name, etx=(True, True), ety=(True, True), etz=(True, True))
#
#     ctrl = pm.ls(ctrl_name)[0]
#     jnt = pm.ls(jnt_name)[0]
#
#     self.connect_new_limbs(jnt, ctrl)
#     self.add_and_link_limb_loc_attribute(ctrl_bs_name, 'controllers')
#
#
# def mirror_facial_limb(self):
#     """
#     Mirror a facial limb by getting the left limb, duplicating it, mirroring
#     it on the right side, applying the right constraints and linking all the
#     new nodes to the limb loc.
#     """
#     # get all the element we need to mirror the limb
#     l_joint_name = self.get_limb_loc_connections('skin_joints')[0]
#     l_ctrl_name = self.get_limb_loc_connections('controllers')[0]
#     l_ctrl_bs_name = self.get_limb_loc_connections('controllers')[1]
#
#     r_joint_name = self.get_r_name(l_joint_name)
#     r_ctrl_name = self.get_r_name(l_ctrl_name)
#     r_ctrl_bs_name = self.get_r_name(l_ctrl_bs_name)
#     jnt_tmp_grp_name = r_joint_name.replace('_skin', '_skin_tmp_grp')
#     ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')
#     ctrl_bs_tmp_grp_name = r_ctrl_bs_name.replace('_anim', '_anim_tmp_grp')
#
#     l_ctrl = pm.ls(l_ctrl_name)[0]
#     l_ctrl_bs = pm.ls(l_ctrl_bs_name)[0]
#     ctrl = pm.ls(r_ctrl_name)[0]
#     jnt = pm.ls(r_joint_name)[0]
#     ctrl_bs = pm.ls(r_ctrl_bs_name)[0]
#
#     # mirror the elements without their group and constraints
#     self.mirror_element(l_joint_name, r_joint_name, jnt_tmp_grp_name)
#     self.mirror_element(l_ctrl.name(), r_ctrl_name, ctrl_tmp_grp_name)
#     self.mirror_element(l_ctrl_bs.name(), r_ctrl_bs_name,
#                         ctrl_bs_tmp_grp_name)
#
#     # apply  the constraint between the joint and its controller
#     self.connect_new_limbs(jnt, ctrl)
#
#     # get rid of the groups that helped to mirror the elements
#     cmds.parent(cmds.listRelatives(jnt_tmp_grp_name)[0], w=True)
#     cmds.delete(jnt_tmp_grp_name)
#     cmds.parent(cmds.listRelatives(ctrl_tmp_grp_name)[0], w=True)
#     cmds.delete(ctrl_tmp_grp_name)
#
#     rig_tools.add_cancel_null(ctrl_bs)
#
#     # change the ctrl's color depending on its side
#     display.set_color(l_ctrl, 'blue')
#     display.set_color(l_ctrl_bs, 'blue')
#     display.set_color(ctrl, 'red')
#     display.set_color(ctrl_bs, 'red')
#
#     base_bs_name = ctrl_bs.replace('_anim', '')
#     self.link_null_nodes(base_bs_name)
#
#     cmds.parent(cmds.listRelatives(ctrl_bs_tmp_grp_name)[0], w=True)
#     cmds.delete(ctrl_bs_tmp_grp_name)
#
#     cmds.transformLimits(
#         r_ctrl_bs_name,
#         etx=(True, True), ety=(True, True), etz=(True, True))
#
#
# def mirror_other_facial_limb(self):
#     """
#     Mirror a facial limb with multiple segments by getting the left limb,
#     duplicating it, mirroring it on the right side, applying the right
#     constraints and linking all the new nodes to the limb loc.
#     """
#     nb_segments = self.segments.get()
#
#     previous_jnt = None
#     previous_ctrl = None
#
#     # get all the left joints and ctrls
#     for i in range(0, nb_segments):
#         l_jnt_name = self.get_limb_loc_connections('skin_joints')[i]
#         r_jnt_name = self.get_r_name(l_jnt_name)
#         jnt_tmp_grp_name = r_jnt_name.replace('_skin', '_skin_tmp_grp')
#         l_ctrl_name = self.get_limb_loc_connections('controllers')[i]
#         r_ctrl_name = self.get_r_name(l_ctrl_name)
#         ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')
#
#         self.mirror_element(l_jnt_name, r_jnt_name, jnt_tmp_grp_name)
#         self.mirror_element(l_ctrl_name, r_ctrl_name, ctrl_tmp_grp_name)
#
#         l_ctrl = pm.ls(l_ctrl_name)[0]
#         r_ctrl = pm.ls(r_ctrl_name)[0]
#         r_jnt = pm.ls(r_jnt_name)[0]
#
#         # change the ctrl's color depending on its side
#         display.set_color(l_ctrl, 'blue')
#         display.set_color(r_ctrl, 'red')
#
#         # parent the right elements the same way as the left ones
#         if (previous_jnt is not None) and (previous_ctrl is not None):
#             cmds.parent(r_jnt_name, previous_jnt)
#             cmds.parent(r_ctrl_name, previous_ctrl)
#         else:
#             cmds.parent(r_jnt_name, w=True)
#             cmds.parent(r_ctrl_name, w=True)
#             trans_node = cmds.listRelatives(r_jnt_name, p=True)[0]
#             self.add_and_link_limb_loc_attribute(trans_node, 'system_nodes')
#
#         self.connect_new_limbs(r_jnt, r_ctrl)
#
#         # get rid of the groups that helped to mirror the elements
#         cmds.delete(jnt_tmp_grp_name)
#         cmds.delete(ctrl_tmp_grp_name)
#
#         basename = r_jnt_name.replace('_skin', '')
#         self.link_null_nodes(basename)
#
#         previous_jnt = r_jnt_name
#         previous_ctrl = r_ctrl_name
#
#
# def create_bs_ctrl(self, ctrl_name):
#     """
#     create a bs ctrl with the shape depending on the typy of limb
#     :param ctrl_name: string
#     """
#     type = self.limb_type
#
#     if type == 'mouth':
#         create.controller(core_name=ctrl_name, shape_preset='Arrow4',
#                           shape_direction=(0, 0, 1))
#     elif type == 'brow':
#         create.controller(core_name=ctrl_name, shape_preset='Brow',
#                           shape_direction=(0, 1, 0))
#     elif type == 'cheek':
#         create.controller(core_name=ctrl_name, shape_preset='Circle')
#     else:
#         create.controller(core_name=ctrl_name, shape_preset='SenzuBean')
