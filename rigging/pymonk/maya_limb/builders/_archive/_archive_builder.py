import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.maya_limb.builders._archive.base_builder import BaseBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class ArchiveBuilder(BaseBuilder):

    @property
    def parent_skin_joints(self):
        return self.parent_pymel_limb.get_skin_joints()

    @property
    def parent_skin_joints_mirror(self):
        return self.parent_pymel_limb.get_skin_joints_mirror()

    @property
    def parent_controllers_mirror(self):
        return self.parent_pymel_limb.get_controllers_mirror()

    def _create_joints(self, guides_list=None,
                       attr=AttributesEnum.SKIN_JOINTS, reorient=True,
                       match_orient=True, suffix='_skin'):
        # create and place the joints on the guides positions and parent them
        # depending on the guides order

        if not pm.hasAttr(self.pymel_limb, attr):
            pm.addAttr(self.pymel_limb, ln=attr, multi=True)

        prev_jnt = None

        # by default the guides_list are the guide joints (if they don't exist
        # some code parts won't work anymore
        if guides_list is None:
            if self.pymel_limb.get_guide_joints():
                guides_list = self.pymel_limb.get_guide_joints()
            else:
                guides_list = self.pymel_limb.get_guides()
                guides_list.pop()
        if self.parent_skin_joints:
            prev_jnt = self.parent_skin_joints[-1]

        # creates the joints with the right name
        for i, guide in enumerate(guides_list):
            LOGGER.info('guide name : {}'.format(guide))
            jnt_name = self.naming_convention.get_name(self.limb_name,
                                                       'base_joint',
                                                       side=self.side_name,
                                                       extra_part=str(i))
            jnt_name = jnt_name.replace('_jnt', suffix)
            pm.select(clear=True)
            jnt = pm.joint(n=jnt_name)
            pm.matchTransform(jnt_name, guide, pos=True, rot=match_orient)
            self.pymel_limb.connect_multi_element(jnt, attr)

            # parent the new jnt at the right place
            if prev_jnt is not None:
                pm.parent(jnt, prev_jnt)

            prev_jnt = jnt

        if reorient:
            # reorient the joints
            first_jnt = self.pymel_limb.get_connected_elements(attr)[0]
            pm.makeIdentity(first_jnt, apply=True, rotate=True)
            pm.joint(first_jnt, edit=True, ch=True, zso=True)
            length = len(self.pymel_limb.get_connected_elements(attr)) - 1
            if length > 0:
                last_jnt_attr = '{}.jo'.format(
                    self.pymel_limb.get_connected_elements(attr)[length])
                pm.setAttr(last_jnt_attr, 0, 0, 0, type="double3")

    def _create_controllers(self, ik_fk=False, joints=None,
                            core_name=None):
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

        try:
            parent_jnt = self.parent_skin_joints[-1]
        except IndexError:
            parent_jnt = self.root.skin_grp

        if core_name is None:
            core_name = self.limb_name

        if ik_fk:
            attr_ctrl = AttributesEnum.FK_CONTROLLERS
            pm.addAttr(self.pymel_limb, ln=attr_ctrl,
                       multi=True)
            fk_attr = AttributesEnum.FK
        if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
            del joints[0]

        # create a ctrl with their null for each joint of the pymel_limb
        for i, joint in enumerate(joints):
            ctrl = create.controller(
                core_name=core_name,
                matrix=pm.xform(joint, q=True, ws=True, matrix=True),
                side=self.side_name,
                extra_part=str(i+1),
                naming_convention=self.naming_convention,
                shape_preset=PymonkEnum.DEFAULT_FK_CONTROLLER,
                line_width=PymonkEnum.CONTROLLER_WIDTH
            )
            null = rig_tools.add_null(ctrl)

            # connect them in the limb at the right place
            self.pymel_limb.connect_multi_element(ctrl, attr_ctrl)
            self.pymel_limb.connect_multi_element(null, attr_sys_nodes)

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
                        self.pymel_limb.get_parent())
                    constraint_switch.add_constraint_switch(['orient'],
                                                            leaders_list, [null],
                                                            ctrl,
                                                            len(leaders_list) - 1)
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
            self.pymel_limb.connect_multi_element(r_joint, mirror_attr)

    def _mirror_joints_with_scale(
            self, suffix='skin', attr=AttributesEnum.SKIN_JOINTS):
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
            pm.parent(
                r_joints[0], self.parent_pymel_limb.get_connected_elements(
                    AttributesEnum.SKIN_JOINTS_MIRROR)[-1])
        else:
            pm.parent(
                r_joints[0], self.parent_pymel_limb.get_connected_elements(
                    AttributesEnum.SKIN_JOINTS)[-1])
        pm.delete(tmp_grp)

        pm.rename(r_joints[0], r_joints[0].replace(
            '_{}1'.format(suffix), '_{}'.format(suffix)))
        # connect every new joint to the pymel_limb
        for r_joint_name in r_joints:
            r_joint = pm.PyNode(r_joint_name)
            self.pymel_limb.connect_multi_element(r_joint, mirror_attr)
            pm.rename(r_joint_name, r_joint_name.replace('l_', 'r_'))

    def other_facial_build(self):
        """
        create a facial limb with multiple segments and no blendshape ctrl
        it uses direct connections
        """

        # get the guide nodes
        guide_list = self.get_limb_loc_connections('guides')

        previous_jnt = None
        previous_ctrl = None

        # create and place the joints on the guides positions and parent them
        # depending on the guide order
        for guide in guide_list:
            cmds.select(None)
            jnt_name = guide.replace('_loc', '_skin')
            cmds.joint(n=jnt_name)
            cmds.matchTransform(jnt_name, guide)
            self.add_and_link_limb_loc_attribute(jnt_name, 'skin_joints')
            if (previous_jnt is not None):
                cmds.parent(jnt_name, previous_jnt)
            previous_jnt = jnt_name

        # reorient the joints
        cmds.joint(self.get_limb_loc_connections('skin_joints')[0],
                   edit=True, oj='xzy', sao='zup', ch=True, zso=True)
        length = len(cmds.getAttr(self.name() + '.skin_joints')[0]) - 1
        cmds.setAttr(str(self.get_limb_loc_connections('skin_joints')[length])
                     + '.jo', 0, 0, 0,
                     type="double3")

        joint_list = self.get_limb_loc_connections('skin_joints')

        # create the controllers on the joints positions, parent them the
        # same way and connect the joints to them
        for joint in joint_list:
            ctrl_name = joint.replace('_skin', '')
            ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
            display.set_color(ctrl, 'yellow')
            ctrl_name = str(ctrl_name) + '_anim'
            cmds.matchTransform(ctrl_name, joint)
            self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')
            if (previous_ctrl is not None):
                cmds.parent(ctrl_name, previous_ctrl)
            previous_ctrl = ctrl_name
            jnt = pm.ls(joint)[0]
            self.connect_new_limbs(jnt, ctrl)


    def facial_build(self):
        """
        Create a default facial limb (joint, skin ctrl, bs ctrl) depending
        on the first guide of the limb loc
        """
        limb_type = cmds.getAttr(self.name() + '.limb_type')

        if len(cmds.getAttr(self.name() + '.guides')[0]) > 1:
            LOGGER.warning('a facial limb should not have more than one guide '
                           'yet')

        # get the guide nodes
        guide = self.get_limb_loc_connections('guides')[0]

        # create and place the joints on the guide position
        cmds.select(None)
        jnt_name = guide.replace('_loc', '_skin')
        cmds.joint(n=jnt_name)
        cmds.matchTransform(jnt_name, guide)

        # create the controller on the joint position
        ctrl_name = jnt_name.replace('_skin', '')
        if limb_type == 'cheek' or limb_type == 'nostril':
            ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
        else:
            ctrl = create.controller(core_name=ctrl_name, shape_preset='Square',
                                     shape_direction=(0, 0, 1))
        display.set_color(ctrl, 'yellow')
        ctrl_name = str(ctrl_name) + '_anim'
        cmds.matchTransform(ctrl_name, guide)

        # create the blendshape controller on the joint position and apply
        # all the parameters and constraints we want
        ctrl_bs_name = jnt_name.replace('_skin', 'bs')
        self.create_bs_ctrl(ctrl_bs_name)
        ctrl_bs_name = str(ctrl_bs_name) + '_anim'
        cmds.matchTransform(ctrl_bs_name, guide)
        ctrl_bs = pm.ls(ctrl_bs_name)[0]
        display.set_color(ctrl_bs, 'yellow')
        rig_tools.add_cancel_null(ctrl_bs)
        cmds.transformLimits(
            ctrl_bs_name, etx=(True, True), ety=(True, True), etz=(True, True))

        ctrl = pm.ls(ctrl_name)[0]
        jnt = pm.ls(jnt_name)[0]

        self.connect_new_limbs(jnt, ctrl)
        self.add_and_link_limb_loc_attribute(ctrl_bs_name, 'controllers')


    def mirror_facial_limb(self):
        """
        Mirror a facial limb by getting the left limb, duplicating it, mirroring
        it on the right side, applying the right constraints and linking all the
        new nodes to the limb loc.
        """
        # get all the element we need to mirror the limb
        l_joint_name = self.get_limb_loc_connections('skin_joints')[0]
        l_ctrl_name = self.get_limb_loc_connections('controllers')[0]
        l_ctrl_bs_name = self.get_limb_loc_connections('controllers')[1]

        r_joint_name = self.get_r_name(l_joint_name)
        r_ctrl_name = self.get_r_name(l_ctrl_name)
        r_ctrl_bs_name = self.get_r_name(l_ctrl_bs_name)
        jnt_tmp_grp_name = r_joint_name.replace('_skin', '_skin_tmp_grp')
        ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')
        ctrl_bs_tmp_grp_name = r_ctrl_bs_name.replace('_anim', '_anim_tmp_grp')

        l_ctrl = pm.ls(l_ctrl_name)[0]
        l_ctrl_bs = pm.ls(l_ctrl_bs_name)[0]
        ctrl = pm.ls(r_ctrl_name)[0]
        jnt = pm.ls(r_joint_name)[0]
        ctrl_bs = pm.ls(r_ctrl_bs_name)[0]

        # mirror the elements without their group and constraints
        self.mirror_element(l_joint_name, r_joint_name, jnt_tmp_grp_name)
        self.mirror_element(l_ctrl.name(), r_ctrl_name, ctrl_tmp_grp_name)
        self.mirror_element(l_ctrl_bs.name(), r_ctrl_bs_name,
                            ctrl_bs_tmp_grp_name)

        # apply  the constraint between the joint and its controller
        self.connect_new_limbs(jnt, ctrl)

        # get rid of the groups that helped to mirror the elements
        cmds.parent(cmds.listRelatives(jnt_tmp_grp_name)[0], w=True)
        cmds.delete(jnt_tmp_grp_name)
        cmds.parent(cmds.listRelatives(ctrl_tmp_grp_name)[0], w=True)
        cmds.delete(ctrl_tmp_grp_name)

        rig_tools.add_cancel_null(ctrl_bs)

        # change the ctrl's color depending on its side
        display.set_color(l_ctrl, 'blue')
        display.set_color(l_ctrl_bs, 'blue')
        display.set_color(ctrl, 'red')
        display.set_color(ctrl_bs, 'red')

        base_bs_name = ctrl_bs.replace('_anim', '')
        self.link_null_nodes(base_bs_name)

        cmds.parent(cmds.listRelatives(ctrl_bs_tmp_grp_name)[0], w=True)
        cmds.delete(ctrl_bs_tmp_grp_name)

        cmds.transformLimits(
            r_ctrl_bs_name,
            etx=(True, True), ety=(True, True), etz=(True, True))


    def mirror_other_facial_limb(self):
        """
        Mirror a facial limb with multiple segments by getting the left limb,
        duplicating it, mirroring it on the right side, applying the right
        constraints and linking all the new nodes to the limb loc.
        """
        nb_segments = self.segments.get()

        previous_jnt = None
        previous_ctrl = None

        # get all the left joints and ctrls
        for i in range(0, nb_segments):
            l_jnt_name = self.get_limb_loc_connections('skin_joints')[i]
            r_jnt_name = self.get_r_name(l_jnt_name)
            jnt_tmp_grp_name = r_jnt_name.replace('_skin', '_skin_tmp_grp')
            l_ctrl_name = self.get_limb_loc_connections('controllers')[i]
            r_ctrl_name = self.get_r_name(l_ctrl_name)
            ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')

            self.mirror_element(l_jnt_name, r_jnt_name, jnt_tmp_grp_name)
            self.mirror_element(l_ctrl_name, r_ctrl_name, ctrl_tmp_grp_name)

            l_ctrl = pm.ls(l_ctrl_name)[0]
            r_ctrl = pm.ls(r_ctrl_name)[0]
            r_jnt = pm.ls(r_jnt_name)[0]

            # change the ctrl's color depending on its side
            display.set_color(l_ctrl, 'blue')
            display.set_color(r_ctrl, 'red')

            # parent the right elements the same way as the left ones
            if (previous_jnt is not None) and (previous_ctrl is not None):
                cmds.parent(r_jnt_name, previous_jnt)
                cmds.parent(r_ctrl_name, previous_ctrl)
            else:
                cmds.parent(r_jnt_name, w=True)
                cmds.parent(r_ctrl_name, w=True)
                trans_node = cmds.listRelatives(r_jnt_name, p=True)[0]
                self.add_and_link_limb_loc_attribute(trans_node, 'system_nodes')

            self.connect_new_limbs(r_jnt, r_ctrl)

            # get rid of the groups that helped to mirror the elements
            cmds.delete(jnt_tmp_grp_name)
            cmds.delete(ctrl_tmp_grp_name)

            basename = r_jnt_name.replace('_skin', '')
            self.link_null_nodes(basename)

            previous_jnt = r_jnt_name
            previous_ctrl = r_ctrl_name


    def create_bs_ctrl(self, ctrl_name):
        """
        create a bs ctrl with the shape depending on the typy of limb
        :param ctrl_name: string
        """
        type = self.limb_type

        if type == 'mouth':
            create.controller(core_name=ctrl_name, shape_preset='Arrow4',
                              shape_direction=(0, 0, 1))
        elif type == 'brow':
            create.controller(core_name=ctrl_name, shape_preset='Brow',
                              shape_direction=(0, 1, 0))
        elif type == 'cheek':
            create.controller(core_name=ctrl_name, shape_preset='Circle')
        else:
            create.controller(core_name=ctrl_name, shape_preset='SenzuBean')
