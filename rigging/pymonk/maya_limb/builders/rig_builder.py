from .base_builder import BaseBuilder
from smks_core.utils.maya import display
from smks_core.rigging import create
from smks_core.rigging import rig_tools
# import maya.cmds as cmds
import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import ACTOR_DIRECTION
from smks_core.rigging import actor
from smks_core.rigging import constraint_switch
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import *
from smks_core.utils.maya.xforms import get_distance_between_items
from smks_core.rigging.attributes import add_scale_attributes
from smks_core.rigging.attributes import create_global_scale_null
from smks_core.rigging import update_item_shape
from smks_core.rigging.display import set_auto_color
from smks_core.utils.maya import bounding_boxes


class RigBuilder(BaseBuilder):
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

    def _create_joints(self, guides_list=None, suffix='skin', suffix_orig='jnt',
                       attr=AttributesEnum.SKIN_JOINTS, reorient=True,
                       match_orient=True):

        if not pm.hasAttr(self.pymel_limb, attr):
            pm.addAttr(self.pymel_limb, ln=attr, multi=True)
        # create and place the joints on the guides positions and parent them
        # depending on the guide order
        prev_jnt = None
        if guides_list is None:
            if self.pymel_limb.get_guide_joints():
                guides_list = self.pymel_limb.get_guide_joints()
            else:
                guides_list = self.pymel_limb.get_guides()
                guides_list.pop()
        if self.parent_skin_joints:
            prev_jnt = self.parent_skin_joints[-1]
        # list_length = len()
        for i, guide in enumerate(guides_list):
            # guide = guides_list[i]
            LOGGER.info('guide name : {}'.format(guide))
            # jnt_name = guide.replace('_{}'.format(suffix_orig),
            #                          '_{}'.format(suffix))
            jnt_name = self.naming_convention.get_name(self.limb_name,
                                                       'base_joint',
                                                       side=self.side_name,
                                                       extra_part=str(i))
            LOGGER.info('jnt name : {}'.format(jnt_name))
            pm.select(clear=True)
            jnt = pm.joint(n=jnt_name)
            pm.matchTransform(jnt_name, guide, pos=True, rot=match_orient)
            self.pymel_limb.connect_element(jnt, attr)

            if prev_jnt is not None:
                pm.parent(jnt, prev_jnt)

            prev_jnt = jnt

        if reorient:
            # reorient the joints
            first_jnt = self.pymel_limb.get_connected_elements(attr)[0]
            pm.makeIdentity(first_jnt, apply=True, rotate=True)
            # pm.joint(first_jnt, edit=True, oj='xzy', sao='zup', ch=True,
            #          zso=True)
            pm.joint(first_jnt, edit=True, ch=True, zso=True)
            length = len(self.pymel_limb.get_connected_elements(attr)) - 1
            if length > 0:
                last_jnt_attr = '{}.jo'.format(
                    self.pymel_limb.get_connected_elements(attr)[length])
                pm.setAttr(last_jnt_attr, 0, 0, 0, type="double3")

        if self.side_name == 'left':
            if self.limb_type == PymonkEnum.SOLE:
                self._mirror_joints_with_scale(suffix=suffix, attr=attr)
            else:
                self._mirror_joints(suffix=suffix, attr=attr)

    def _create_root_elements(self):
        # actor.actorize()
        # """Create a position and traj anim controllers from selected items."""
        DEFAULT_SHAPE = 'Square'
        DEFAULT_COLOR = 'yellow'
        size = -1
        add_fly = False
        add_setup_root_grp = True
        add_anim_grp = True
        add_skin_grp = True

        # no need to define naming_convention as it is already in the
        # __init__ method of the mother class BaseBuilder
        # naming_convention = DEFAULT_NAMING_CONVENTION

        anims = []
        setup_root_grp = None
        if add_setup_root_grp:
            # setup_root_grp = actor.get_grp(
            #     'setup_root', naming_convention=naming_convention)

            # Create groups with the dedicated method from BaseBuilder (which
            # already knows the appropriate naming convention)
            setup_root_grp = self.create_core_group('setup_root')
            self.pymel_limb.connect_element(setup_root_grp,
                                            AttributesEnum.SYSTEM_NODES)
            # system_grp = actor.get_grp(
            #     'system', naming_convention=naming_convention)
            system_grp = self.create_core_group('system')
            self.pymel_limb.connect_element(system_grp,
                                            AttributesEnum.SYSTEM_NODES)
            pm.parent(system_grp, setup_root_grp)
            pm.hide(system_grp)

        # Define anim_grp -----------------------------------------------------
        anim_grp = None
        if add_anim_grp:
            # anim_grp = actor.get_grp('anim', naming_convention=naming_convention)
            anim_grp = self.create_core_group('anim')
            self.pymel_limb.connect_element(anim_grp,
                                            AttributesEnum.SYSTEM_NODES)
            if setup_root_grp:
                pm.parent(anim_grp, setup_root_grp)

        # Define skin_grp -----------------------------------------------------
        if add_skin_grp:
            # skin_grp = actor.get_grp('skin',
            #                          naming_convention=naming_convention)
            skin_grp = self.create_core_group('skin')
            self.pymel_limb.connect_element(skin_grp,
                                            AttributesEnum.SKIN_JOINTS)
            if setup_root_grp:
                pm.parent(skin_grp, setup_root_grp)
        # -------------------------------------------------------------------------

        CONTROLLERS_DICT = {
            self.naming_convention.get_first_controller_name(): {
                'color': 'green'},
            self.naming_convention.get_second_controller_name(): {
                'shape': 'Arrow4'},
            self.naming_convention.get_third_controller_name(): {
                'shape': 'Fly'},
        }
        settings = [
            self.naming_convention.get_first_controller_name(),
            self.naming_convention.get_second_controller_name()
        ]
        if add_fly:
            settings.append(self.naming_convention.get_third_controller_name())

        for core_name in settings:
            ctrl_dict = CONTROLLERS_DICT.get(core_name)
            shape_preset = ctrl_dict.get('shape', DEFAULT_SHAPE)

            anim = create.controller(
                core_name=core_name,
                naming_convention=self.naming_convention,
                side='center',
                scale=(size, ) * 3,
                shape_direction=tuple(ACTOR_DIRECTION),
                shape_preset=shape_preset,
                line_width=2
            )
            self.pymel_limb.connect_element(anim,
                                            AttributesEnum.CONTROLLERS)
            # Set controller color
            color = ctrl_dict.get('color', DEFAULT_COLOR)
            display.set_color(anim, color)

            anim = pm.PyNode(anim)
            if anims:
                pm.parent(anim, anims[-1])
                null = rig_tools.add_null(
                    anim, naming_convention=self.naming_convention)
                self.pymel_limb.connect_element(null,
                                                AttributesEnum.SYSTEM_NODES)
            else:
                if anim_grp:
                    pm.parent(anim, anim_grp)
                else:
                    if setup_root_grp:
                        pm.parent(anim, setup_root_grp)
            anims.append(anim)
        add_scale_attributes(anims[0])
        global_scale_null = create_global_scale_null(pos_anim=anims[-1])
        self.pymel_limb.connect_element(global_scale_null,
                                        AttributesEnum.SYSTEM_NODES)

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

    def _get_leaders_for_constraint_switch(self, pymel_limb, is_mirror=False):
        if pymel_limb.label == PymonkEnum.ROOT:
            leaders_list=[]
            leaders_list.append('World')
            for ctrl in pymel_limb.get_controllers():
                leaders_list.append(ctrl)
            return leaders_list
        else:
            leaders_list = self._get_leaders_for_constraint_switch(
                pymel_limb.get_parent(), is_mirror)
            if is_mirror and pymel_limb.get_side_name() == 'left':
                leaders_list.append(pymel_limb.get_controllers_mirror()[-1])
            else:
                leaders_list.append(pymel_limb.get_controllers()[-1])
            return leaders_list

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

    def _rev_foot_rig(self, is_mirror=False):
        leg_limb = self.parent_pymel_limb.get_parent().get_parent()
        if not is_mirror:
            # create the reverse foot chain
            guides_list = self.pymel_limb.get_guide_joints()
            guides_list.reverse()
            guides_list.append(self.parent_pymel_limb.get_guide_joints()[0])
            guides_list.append(
                self.parent_pymel_limb.get_parent().get_guide_joints()[0])
            self._create_joints(guides_list=guides_list, suffix='rv_foot_jnt',
                                reorient=False, match_orient=False)

            # create the IK chain
            IK_guides_list = []
            IK_guides_list.append(
                self.parent_pymel_limb.get_parent().get_guide_joints()[0])
            IK_guides_list.append(self.parent_pymel_limb.get_guide_joints()[0])
            IK_guides_list.append(self.pymel_limb.get_guide_joints()[0])
            self._create_joints(guides_list=IK_guides_list, suffix='ik_jnt',
                                attr=AttributesEnum.IK_JOINTS,
                                match_orient=False)

            # and the FK chain
            self._create_joints(guides_list=IK_guides_list, suffix='fk_jnt',
                                attr=AttributesEnum.IK_SNAP)

            ik_jnt_attr = AttributesEnum.IK_JOINTS
            jnt_attr = AttributesEnum.SKIN_JOINTS
            sys_attr = AttributesEnum.SYSTEM_NODES
            ik_ctrl_attr = AttributesEnum.CONTROLLERS_IK
            fk_ctrl_attr = AttributesEnum.CONTROLLERS_FK
            ik_snap_attr = AttributesEnum.IK_SNAP
            ik_attr = AttributesEnum.IK
            fk_attr = AttributesEnum.FK
            side = ''
            if self.side_name == 'left':
                side = 'l_'

            #resize the traj and pos ctrl
            foot_x_value = pm.xform(guides_list[0],
                                    q=True, ws=True, t=True)[0] * 2
            root_ctrls = self.pymel_limb.root.get_connected_elements(
                AttributesEnum.CONTROLLERS)
            for root_ctrl in root_ctrls:
                update_item_shape._set_shape_scale(root_ctrl.getShape(),
                                                   (foot_x_value, 1,
                                                    foot_x_value))
        else:
            ik_jnt_attr = AttributesEnum.IK_JOINTS_MIRROR
            jnt_attr = AttributesEnum.SKIN_JOINTS_MIRROR
            sys_attr = AttributesEnum.SYSTEM_NODES_MIRROR
            ik_ctrl_attr = AttributesEnum.CONTROLLERS_MIRROR_IK
            fk_ctrl_attr = AttributesEnum.CONTROLLERS_MIRROR_FK
            ik_snap_attr = AttributesEnum.IK_SNAP_MIRROR
            ik_attr = AttributesEnum.IK_MIRROR
            fk_attr = AttributesEnum.FK_MIRROR
            pm.addAttr(self.pymel_limb, ln=sys_attr, multi=True)
            side = 'r_'

        # parent the chains to their system_grp
        grp_name = '{}{}_system_grp'.format(side, self.pymel_limb.label)
        pm.group(em=True, n=grp_name,
                 parent=self.pymel_limb.root.get_system_nodes()[1])
        pm.parent(self.pymel_limb.get_connected_elements(jnt_attr)[0],
                  grp_name)
        pm.parent(self.pymel_limb.get_connected_elements(ik_jnt_attr)[0],
                  grp_name)
        pm.parent(self.pymel_limb.get_connected_elements(ik_snap_attr)[0],
                  grp_name)
        pm.scaleConstraint(self.pymel_limb.root.get_system_nodes()[-1],
                           grp_name)

        # create the 2 IK
        pm.addAttr(self.pymel_limb, ln=ik_ctrl_attr, multi=True)
        ik_toe_name = self.pymel_limb.get_connected_elements(
            ik_jnt_attr)[1].replace('_jnt', '')
        ik_toe = pm.ikHandle(sj=self.pymel_limb.get_connected_elements(
            ik_jnt_attr)[-2], ee=self.pymel_limb.get_connected_elements(
                        ik_jnt_attr)[-1], sol='ikSCsolver', n=ik_toe_name)
        self.pymel_limb.connect_element(ik_toe[0], sys_attr)
        ik_foot_name = self.pymel_limb.get_connected_elements(
            ik_jnt_attr)[0].replace('_jnt', '')
        ik_foot = pm.ikHandle(sj=self.pymel_limb.get_connected_elements(
            ik_jnt_attr)[-3], ee=self.pymel_limb.get_connected_elements(
                        ik_jnt_attr)[-2], sol='ikSCsolver', n=ik_foot_name)
        self.pymel_limb.connect_element(ik_foot[0], sys_attr)

        # create the constraints between the reverse foot and the other elements
        pm.parent(ik_foot[0], self.pymel_limb.get_connected_elements(
            jnt_attr)[-2])
        last_ik_leg_jnt = leg_limb.get_connected_elements(ik_jnt_attr)[-1]
        ik_leg_ctrl = leg_limb.get_connected_elements(ik_ctrl_attr)[-1]
        pm.parentConstraint(last_ik_leg_jnt,
                            self.pymel_limb.get_connected_elements(
                                ik_jnt_attr)[0], mo=True)
        pm.parentConstraint(self.pymel_limb.get_connected_elements(
            jnt_attr)[-1], ik_leg_ctrl, mo=True)

        # creating other rev_foot jnts for specific movments
        toe_jnt_base = self.pymel_limb.get_connected_elements(jnt_attr)[-2]
        swing_jnt_name = toe_jnt_base.replace('_rv_foot_jnt',
                                              '_swing_rv_foot_jnt')
        swing_jnt = pm.joint(n=swing_jnt_name)
        pm.matchTransform(swing_jnt_name, toe_jnt_base, pos=True)
        toe_jnt_name = toe_jnt_base.replace('_rv_foot_jnt', '_tip_rv_foot_jnt')
        toe_jnt = pm.joint(n=toe_jnt_name)
        pm.matchTransform(toe_jnt_name, toe_jnt_base, pos=True)
        toetip_jnt_base = self.pymel_limb.get_connected_elements(jnt_attr)[-3]
        toetip_jnt_name = toetip_jnt_base.replace('_rv_foot_jnt',
                                                  '_tip_rv_foot_jnt')
        toetip_jnt = pm.joint(n=toetip_jnt_name)
        pm.matchTransform(toetip_jnt_name, toetip_jnt_base, pos=True)
        pm.parent(swing_jnt, toetip_jnt_base)
        pm.parent(toetip_jnt, toe_jnt)
        pm.parent(toe_jnt, swing_jnt)
        pm.parent(toe_jnt_base, swing_jnt)
        pm.parent(ik_toe[0], toetip_jnt)
        pm.joint(toe_jnt, edit=True, oj='xzy', sao='zup', ch=True,
                 zso=True)
        self.pymel_limb.connect_element(swing_jnt, jnt_attr)
        self.pymel_limb.connect_element(toe_jnt, jnt_attr)
        self.pymel_limb.connect_element(toetip_jnt, jnt_attr)

        # create ik ctrl
        ik_ctrl_name = '{}{}_ik'.format(side, self.pymel_limb.label)

        # Get dimensions
        ik_ctrl_scale = bounding_boxes.get_dimensions_from_joints(
            self.pymel_limb.get_connected_elements(jnt_attr))

        ik_ctrl = create.controller(core_name=ik_ctrl_name, line_width=2,
                                    shape_preset='Cube', scale=ik_ctrl_scale)
        set_auto_color([ik_ctrl])
        pm.xform(ik_ctrl, ws=True, matrix=pm.xform(ik_leg_ctrl, q=True, ws=True,
                                                   matrix=True))
        rv_foot_null = rig_tools.add_null(
            self.pymel_limb.get_connected_elements(jnt_attr)[0])
        pm.parentConstraint(ik_ctrl, rv_foot_null, mo=True)
        ik_ctrl_null = rig_tools.add_null(ik_ctrl)
        ik_ctrl_grp = pm.group(em=True,
                               p=self.pymel_limb.root.get_system_nodes()[2],
                               n='{}_grp'.format(ik_ctrl))
        pm.scaleConstraint(self.pymel_limb.root.get_system_nodes()[-1],
                           ik_ctrl_grp)
        pm.parent(ik_ctrl_null, ik_ctrl_grp)
        self.pymel_limb.connect_element(ik_ctrl, ik_ctrl_attr)
        self.pymel_limb.connect_element(ik_ctrl_null, sys_attr)
        pm.connectAttr('{}.{}'.format(self.pymel_limb, ik_attr),
                       '{}.visibility'.format(ik_ctrl_null))

        # fk ctrl and constraints
        pm.addAttr(self.pymel_limb, ln=fk_ctrl_attr, multi=True)
        toe_fk_jnt = self.pymel_limb.get_connected_elements(ik_snap_attr)[1]
        toe_fk_ctrl_name = self.pymel_limb.get_connected_elements(
            ik_snap_attr)[1].replace('_jnt', '')
        toe_fk_ctrl = create.controller(core_name=toe_fk_ctrl_name,
                                        shape_preset='Circle')
        guide_jnt = self.parent_pymel_limb.get_guide_joints()[0]
        update_item_shape.update_items_shape([toe_fk_ctrl], guide_jnt,
                                             line_width=2)
        set_auto_color([toe_fk_ctrl])
        pm.xform(toe_fk_ctrl, ws=True, matrix=pm.xform(toe_fk_jnt, q=True,
                                                       ws=True, matrix=True))
        pm.parent(toe_fk_ctrl, leg_limb.get_connected_elements(
            fk_ctrl_attr)[-1])
        toe_fk_null = rig_tools.add_null(toe_fk_ctrl)
        pm.parentConstraint(toe_fk_ctrl, toe_fk_jnt, mo=True)
        self.pymel_limb.connect_element(toe_fk_ctrl, fk_ctrl_attr)
        self.pymel_limb.connect_element(toe_fk_null, sys_attr)

        # constraints with skin chain and switch
        toe_skin = self.parent_pymel_limb.get_connected_elements(
            jnt_attr)[-1]
        toe_ik_jnt = self.pymel_limb.get_connected_elements(ik_jnt_attr)[1]
        constr = pm.parentConstraint(toe_fk_jnt, toe_skin, mo=True)
        last_attr = pm.listAttr(constr)[-1]
        pm.connectAttr('{}.{}'.format(self.pymel_limb, fk_attr),
                       '{}.{}'.format(constr, last_attr))
        pm.parentConstraint(toe_ik_jnt, toe_skin, mo=True)
        last_attr = pm.listAttr(constr)[-1]
        pm.connectAttr('{}.{}'.format(self.pymel_limb, ik_attr),
                       '{}.{}'.format(constr, last_attr))

        self._create_foot_attr(ik_ctrl, jnt_attr, sys_attr, side)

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

    def _create_controllers(self, is_mirror=False, ik_fk=False, joints=None):
        # create the controllers on the joints positions, parent them the
        # same way and constraint the joints to them
        prev_ctrl = None
        try:
            prev_ctrl = self.parent_controllers[-1]
        except (pm.MayaAttributeError, IndexError) as e:
            LOGGER.warning('Ignoring {}'.format(e))

        attr_ctrl = AttributesEnum.CONTROLLERS
        attr_sys_nodes = AttributesEnum.SYSTEM_NODES
        if joints is None:
            joints = self.pymel_limb.get_skin_joints()
        parent_jnt = self.parent_skin_joints[-1]

        if ik_fk and not is_mirror:
            attr_ctrl = AttributesEnum.CONTROLLERS_FK
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
            fk_attr = AttributesEnum.FK
        if is_mirror:
            attr_ctrl = AttributesEnum.CONTROLLERS_MIRROR
            if ik_fk:
                attr_ctrl = AttributesEnum.CONTROLLERS_MIRROR_FK
                fk_attr = AttributesEnum.FK_MIRROR
            else:
                joints = self.pymel_limb.get_skin_joints_mirror()
            attr_sys_nodes = AttributesEnum.SYSTEM_NODES
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
            try:
                prev_ctrl = self.parent_controllers_mirror[-1]
            except (pm.MayaAttributeError, IndexError) as e:
                LOGGER.warning('Ignoring: {}'.format(e))
            try:
                parent_jnt = self.parent_skin_joints_mirror[-1]
            except pm.MayaAttributeError as e:
                LOGGER.warning('Ignoring {}'.format(e))
        if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
            del joints[0]
        # i = 0
        # create a ctrl with their null for each joint of the pymel_limb
        for i, joint in enumerate(joints):
            # if ik_fk:
            #     ctrl_name = joint.replace('_jnt', '')
            # else:
            #     ctrl_name = joint.replace('_skin', '')
            ctrl = create.controller(
                core_name=self.limb_name,
                matrix=pm.xform(joint, q=True, ws=True, matrix=True),
                side=self.side_name,
                extra_part=str(i),
                naming_convention=self.naming_convention,
                shape_preset=PymonkEnum.DEFAULT_FK_CONTROLLER,
                line_width=PymonkEnum.CONTROLLER_WIDTH
            )
            # pm.xform(ctrl, ws=True,
            #          matrix=)
            null = rig_tools.add_null(ctrl)

            # connect them in the limb at the right place
            self.pymel_limb.connect_element(ctrl, attr_ctrl)
            self.pymel_limb.connect_element(null, attr_sys_nodes)

            # if not the first ctrl parent them to the previous one
            if prev_ctrl is None:
                pm.parent(null, 'anim_grp')
                pm.parentConstraint(parent_jnt, null, mo=True)
            else:
                pm.parent(null, prev_ctrl)
                if i == 0 and self.parent_pymel_limb.ik_fk.get() == 1:
                    pm.parentConstraint(parent_jnt, null, mo=True)

            if i == 0:
                if ik_fk or pm.getAttr(self.pymel_limb.orient_switch) == 1:
                    leaders_list = self._get_leaders_for_constraint_switch(
                        self.pymel_limb.get_parent(), is_mirror)
                    constraint_switch.constraint_switch(['orient'],
                                                        leaders_list, [null],
                                                        ctrl,
                                                        len(leaders_list)-1)
                    if ik_fk:
                        pm.connectAttr('{}.{}'.format(self.pymel_limb, fk_attr),
                                       '{}.visibility'.format(null))
            if i < len(self.pymel_limb.get_guide_joints()):
                guide_jnt = self.pymel_limb.get_guide_joints()[i]
                update_item_shape.update_items_shape([ctrl], guide_jnt,
                                                     line_width=2)

            # then constrain the related joint to it
            prev_ctrl = ctrl
            pm.parentConstraint(ctrl, joint, mo=True)
            i = i + 1
            if is_mirror:
                set_auto_color([ctrl])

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

    def _create_rig(self):
        # create the whole rig of this limb
        if self.limb_type == PymonkEnum.ROOT:
            self._create_root_elements()
        elif self.limb_type == PymonkEnum.SOLE:
            self._link_ikfk_from_parent()
            self._rev_foot_rig()
            if self.side_name == 'left':
                self._link_ikfk_from_parent(True)
                self._rev_foot_rig(True)
        else:
            self._create_joints()
            if self.ik_fk == 1:
                self._create_ik_fk()
                if self.side_name == 'left':
                    self._create_ik_fk(True)
            else:
                if not self.pymel_limb.label == 'toes':
                    self._create_controllers()
                if self.pymel_limb.label == 'foot' or \
                        self.pymel_limb.label == 'toes':
                    self._link_ikfk_from_parent()
                if self.side_name == 'left':
                    if not self.pymel_limb.label == 'toes':
                        self._create_controllers(True)
                    if self.pymel_limb.label == 'foot' or \
                            self.pymel_limb.label == 'toes':
                        self._link_ikfk_from_parent(True)

    def _reparent_child(self, child_limb):
        LOGGER.info('reparent_child')
        LOGGER.info('child_limb : {}'.format(child_limb))
        child_mirror = False
        last_joint_mirror = self.pymel_limb.get_skin_joints()[-1]
        last_ctrl_mirror = self.pymel_limb.get_controllers()[-1]
        if pm.hasAttr(child_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
            child_mirror = True
            if pm.hasAttr(self.pymel_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
                last_joint_mirror = self.pymel_limb.get_skin_joints_mirror()[-1]
                last_ctrl_mirror = self.pymel_limb.get_controllers_mirror()[-1]
        # reparent joints
        pm.parent(child_limb.get_skin_joints()[0],
                  self.pymel_limb.get_skin_joints()[-1])

        if child_mirror:
            pm.parent(child_limb.get_skin_joints_mirror()[0],
                      last_joint_mirror)

        if child_limb.get_controllers():
            child_ctrl_null = pm.listRelatives(
                child_limb.get_controllers()[0], p=True)[0]
            if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
                pm.parentConstraint(self.pymel_limb.get_skin_joints()[-1],
                                    child_ctrl_null,
                                    mo=True)
                if child_mirror:
                    child_ctrl_null_mirror = pm.listRelatives(
                        child_limb.get_controllers_mirror()[0], p=True)[0]
                    pm.parentConstraint(last_joint_mirror,
                                        child_ctrl_null_mirror,
                                        mo=True)
            else:
                if pm.getAttr(self.pymel_limb.ik_fk) == 0:
                    pm.parent(child_ctrl_null,
                              self.pymel_limb.get_controllers()[-1])
                    if child_mirror:
                        child_ctrl_null_mirror = pm.listRelatives(
                            child_limb.get_controllers_mirror()[0], p=True)[0]
                        pm.parent(child_ctrl_null_mirror, last_ctrl_mirror)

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
