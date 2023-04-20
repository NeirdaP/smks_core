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
            attr_ctrl = AttributesEnum.FK_ANIMS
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

    def _create_ik_stretch(self):
        """
        Add ik stretch system to ik_joints
        """
        ik_joints = self.ik_joints
        ik_ctrl_attr = self.ik_anim
        switch_ctrl = self.switch_anim
        grp_name = self.system_grp

        ik_ctrl = self.pymel_limb.get_connected_elements(ik_ctrl_attr)[1]
        pm.addAttr(ik_ctrl, ln='ik_stretch_on', k=True, max=1, min=0, dv=1)
        pm.addAttr(ik_ctrl, ln='pin', k=True, max=1, min=0, dv=0)
        pm.addAttr(ik_ctrl, ln='length_1', k=True, max=10, min=0.05, dv=1)
        pm.addAttr(ik_ctrl, ln='length_2', k=True, max=10, min=0.05, dv=1)

        # get default
        default_length1 = get_distance_between_items(
            ik_joints[0], ik_joints[1])
        const_default_length1 = pm.createNode(
            'floatConstant', n=f'{self.pymel_limb}_const_default_length1')
        self.pymel_limb.connect_multi_element(const_default_length1,
                                              SYSTEM_NODES)
        pm.setAttr('{}.inFloat'.format(const_default_length1), default_length1)
        scale_mult1 = pm.createNode(
            'multiplyDivide', n='{}_scale_mult1'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(scale_mult1, SYSTEM_NODES)
        pm.connectAttr('{}.outFloat'.format(const_default_length1),
                       '{}.input1X'.format(scale_mult1))
        pm.connectAttr('{}.scaleY'.format(
            self.pymel_limb.root.get_connected_elements(SYSTEM_NODES)[-1]),
            '{}.input2X'.format(scale_mult1))
        default_length2 = get_distance_between_items(
            ik_joints[1], ik_joints[2])
        const_default_length2 = pm.createNode(
            'floatConstant', n='{}_const_default_length2'.format(
                self.pymel_limb))
        self.pymel_limb.connect_multi_element(const_default_length2,
                                              SYSTEM_NODES)
        pm.setAttr('{}.inFloat'.format(const_default_length2), default_length2)
        scale_mult2 = pm.createNode(
            'multiplyDivide', n='{}_scale_mult2'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(scale_mult2, SYSTEM_NODES)
        pm.connectAttr('{}.outFloat'.format(const_default_length2),
                       '{}.input1X'.format(scale_mult2))
        pm.connectAttr('{}.scaleY'.format(
            self.pymel_limb.root.get_connected_elements(SYSTEM_NODES)[-1]),
            '{}.input2X'.format(scale_mult2))

        default_total_length = pm.createNode(
            'plusMinusAverage', n='{}_default_total_length'.format(
                self.pymel_limb))
        self.pymel_limb.connect_multi_element(default_total_length,
                                              SYSTEM_NODES)
        pm.connectAttr('{}.outputX'.format(scale_mult1),
                       '{}.input1D[0]'.format(default_total_length))
        pm.connectAttr('{}.outputX'.format(scale_mult2),
                       '{}.input1D[1]'.format(default_total_length))

        # get distance between first and last joint
        dist = pm.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 1))
        self.pymel_limb.connect_multi_element(dist, SYSTEM_NODES)
        dist_loc1 = pm.listConnections('{}.startPoint'.format(dist),
                                       d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(dist_loc1, SYSTEM_NODES)
        dist_loc2 = pm.listConnections('{}.endPoint'.format(dist),
                                       d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(dist_loc2, SYSTEM_NODES)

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
        self.pymel_limb.connect_multi_element(pv_dist1, SYSTEM_NODES)
        pm.parent(pv_dist1, grp_name)
        pv_dist1_loc1 = pm.listConnections('{}.startPoint'.format(pv_dist1),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist1_loc1, SYSTEM_NODES)
        pm.xform(pv_dist1_loc1, ws=True, matrix=pm.xform(dist_loc1, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist1_loc1, grp_name)
        pm.parentConstraint(dist_loc1, pv_dist1_loc1)

        pv_dist1_loc2 = pm.listConnections(f'{pv_dist1}.endPoint',
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist1_loc2, SYSTEM_NODES)
        pm.xform(pv_dist1_loc2, ws=True, matrix=pm.xform(pv_ctrl, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist1_loc2, grp_name)
        pm.parentConstraint(pv_ctrl, pv_dist1_loc2)
        ratio_pv1_div = pm.createNode('multiplyDivide',
                                      n=f'{self.pymel_limb}_ratio_pv1_div')
        self.pymel_limb.connect_multi_element(ratio_pv1_div, SYSTEM_NODES)
        ratio_pv1_div.operation.set(2)
        pm.connectAttr(pv_dist1.distance, ratio_pv1_div.input1X)
        pm.connectAttr(scale_mult1.outputX, ratio_pv1_div.input2X)

        pv_dist2 = pm.distanceDimension(sp=(0, 0, 0), ep=(0, 0, 1))
        self.pymel_limb.connect_multi_element(pv_dist2, SYSTEM_NODES)
        pm.parent(pv_dist2, grp_name)
        pv_dist2_loc1 = pm.listConnections('{}.startPoint'.format(pv_dist2),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist2_loc1, SYSTEM_NODES)
        pm.xform(pv_dist2_loc1, ws=True, matrix=pm.xform(pv_ctrl, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist2_loc1, grp_name)
        pm.parentConstraint(pv_ctrl, pv_dist2_loc1)

        pv_dist2_loc2 = pm.listConnections('{}.endPoint'.format(pv_dist2),
                                           d=False, s=True)[0]
        self.pymel_limb.connect_multi_element(pv_dist2_loc2, SYSTEM_NODES)
        pm.xform(pv_dist2_loc2, ws=True, matrix=pm.xform(dist_loc2, q=True,
                                                         ws=True, matrix=True))
        pm.parent(pv_dist2_loc2, grp_name)
        pm.parentConstraint(dist_loc2, pv_dist2_loc2)
        ratio_pv2_div = pm.createNode(
            'multiplyDivide', n='{}_ratio_pv2_div'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(ratio_pv2_div, SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(ratio_pv2_div), 2)
        pm.connectAttr('{}.distance'.format(pv_dist2),
                       '{}.input1X'.format(ratio_pv2_div))
        pm.connectAttr('{}.outputX'.format(scale_mult2),
                       '{}.input2X'.format(ratio_pv2_div))

        # math nodes for stretch
        stretch_cnd = pm.createNode(
            'condition', n='{}_stretch_cnd'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(stretch_cnd, SYSTEM_NODES)
        pm.setAttr('{}.operation'.format(stretch_cnd), 2)
        pm.setAttr('{}.secondTerm'.format(stretch_cnd), 1)
        stretch_attr_cnd = pm.createNode(
            'condition', n='{}_stretch_attr_cnd'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(stretch_attr_cnd, SYSTEM_NODES)
        pm.connectAttr('{}.ik_stretch_on'.format(ik_ctrl),
                       '{}.firstTerm'.format(stretch_attr_cnd))
        pm.setAttr('{}.secondTerm'.format(stretch_attr_cnd), 1)
        ratio_div = pm.createNode(
            'multiplyDivide', n='{}_ratio_div'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(ratio_div, SYSTEM_NODES)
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
        self.pymel_limb.connect_multi_element(length1_mult, SYSTEM_NODES)
        pm.connectAttr('{}.length_1'.format(ik_ctrl),
                       '{}.input1X'.format(length1_mult))
        pm.connectAttr('{}.outColorR'.format(stretch_attr_cnd),
                       '{}.input2X'.format(length1_mult))
        length1_total_blend = pm.createNode(
            'blendColors', n='{}_length1_total_blend'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(length1_total_blend, SYSTEM_NODES)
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
        self.pymel_limb.connect_multi_element(length2_mult, SYSTEM_NODES)
        pm.connectAttr('{}.length_2'.format(ik_ctrl),
                       '{}.input1X'.format(length2_mult))
        pm.connectAttr('{}.outColorR'.format(stretch_attr_cnd),
                       '{}.input2X'.format(length2_mult))
        length2_total_blend = pm.createNode(
            'blendColors', n='{}_length2_total_blend'.format(self.pymel_limb))
        self.pymel_limb.connect_multi_element(length2_total_blend, SYSTEM_NODES)
        pm.connectAttr('{}.pin'.format(ik_ctrl),
                       '{}.blender'.format(length2_total_blend))
        pm.connectAttr('{}.outputX'.format(ratio_pv2_div),
                       '{}.color1R'.format(length2_total_blend))
        pm.connectAttr('{}.outputX'.format(length2_mult),
                       '{}.color2R'.format(length2_total_blend))
        pm.connectAttr('{}.outputR'.format(length2_total_blend),
                       '{}.scaleX'.format(ik_joints[1]))

    def _create_foot_attr(self, ctrl, jnt_attr, sys_attr):
        # create all the foot attrs and their constraints in the foot IK ctrl
        rv_jnts = self.pymel_limb.get_connected_elements(jnt_attr)
        if pm.getAttr(f'{rv_jnts[1]}.translateX') > 0:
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
        toe_null = add_null(toe_jnt)
        toe_null_null = add_null(toe_null)
        tip_null = add_null(tip_jnt)

        # foot roll
        pm.addAttr(ctrl, ln='foot_roll', k=True)
        pm.addAttr(ctrl, ln='foot_roll_angle', k=True, dv=45)

        fr_heel_cnd = pm.createNode('condition',
                                    n=f'{self.pymel_limb}_fr_heel_cnd')
        pm.setAttr(f'{fr_heel_cnd}.operation', 4)
        pm.setAttr(f'{fr_heel_cnd}.colorIfFalseR', 0)
        pm.connectAttr(f'{ctrl}.foot_roll', f'{fr_heel_cnd}.firstTerm')
        pm.connectAttr(f'{ctrl}.foot_roll', f'{fr_heel_cnd}.colorIfTrueR')
        pm.connectAttr(f'{fr_heel_cnd}.outColorR', f'{heel_jnt}.rotateX')

        fr_set_range = pm.createNode('setRange',
                                     n=f'{self.pymel_limb}_fr_set_range')
        pm.connectAttr(f'{ctrl}.foot_roll', f'{fr_set_range}.valueX')
        pm.connectAttr(f'{ctrl}.foot_roll_angle', f'{fr_set_range}.maxX')
        pm.setAttr(f'{fr_set_range}.oldMaxX', 50)

        const_50 = pm.createNode('floatConstant',
                                 n=f'{self.pymel_limb}_const_50')
        pm.setAttr(f'{const_50}.inFloat', 50)
        fr_tip_minus = pm.createNode(
            'plusMinusAverage', n=f'{self.pymel_limb}_fr_tip_minus')
        pm.setAttr(f'{fr_tip_minus}.operation', 2)
        pm.connectAttr(f'{ctrl}.foot_roll', f'{fr_tip_minus}.input1D[0]')
        pm.connectAttr(f'{const_50}.outFloat', f'{fr_tip_minus}.input1D[1]')
        fr_tip_cnd = pm.createNode('condition',
                                   n=f'{self.pymel_limb}_fr_tip_cnd')
        pm.setAttr(f'{fr_tip_cnd}.operation', 2)
        pm.setAttr(f'{fr_tip_cnd}.colorIfFalseR', 0)
        pm.setAttr(f'{fr_tip_cnd}.secondTerm', 50)
        pm.connectAttr(f'{ctrl}.foot_roll', f'{fr_tip_cnd}.firstTerm')
        pm.connectAttr(f'{fr_tip_minus}.output1D', f'{fr_tip_cnd}.colorIfTrueR')
        pm.connectAttr(f'{fr_tip_cnd}.outColorR', f'{tip_jnt}.rotateX')
        pm.connectAttr(f'{fr_set_range}.outValueX',
                       f'{fr_tip_cnd}.colorIfFalseG')

        fr_set_range2 = pm.createNode('setRange',
                                      n=f'{self.pymel_limb}_fr_set_range2')
        pm.connectAttr(f'{ctrl}.foot_roll', f'{fr_set_range2}.valueX')
        pm.setAttr(f'{fr_set_range2}.oldMinX', 50)
        pm.setAttr(f'{fr_set_range2}.oldMaxX', 100)
        pm.connectAttr(f'{ctrl}.foot_roll_angle', f'{fr_set_range2}.minX')
        pm.setAttr(f'{fr_set_range2}.maxX', 0)
        pm.connectAttr(f'{fr_set_range2}.outValueX',
                       f'{fr_tip_cnd}.colorIfTrueG')
        pm.connectAttr(f'{fr_tip_cnd}.outColorG', f'{toe_jnt}.rotateX')

        # other attr
        pm.addAttr(ctrl, ln='move_heel', k=True)
        pm.connectAttr(f'{ctrl}.move_heel', f'{toe_null}.rotateX')

        pm.addAttr(ctrl, ln='tip_toe', k=True)
        pm.connectAttr(f'{ctrl}.tip_toe', f'{tip_null}.rotateX')

        pm.addAttr(ctrl, ln='toe_flex', k=True)
        pm.connectAttr('{ctrl}.toe_flex', '{toetap_jnt}.rotateY')

        pm.addAttr(ctrl, ln='toe_bend', k=True)
        pm.connectAttr(f'{ctrl}.toe_bend', f'{toetap_jnt}.rotateZ')

        pm.addAttr(ctrl, ln='toe_twist', k=True)
        pm.connectAttr(f'{ctrl}.toe_twist', f'{toetap_jnt}.rotateX')

        pm.addAttr(ctrl, ln='swing', k=True)
        pm.connectAttr(f'{ctrl}.swing', f'{swing_jnt}.rotateY')

        # bank attr
        pm.addAttr(ctrl, ln='bank', k=True)
        bank_cnd = pm.createNode('condition', n=f'{self.pymel_limb}_bank_cnd')
        pm.setAttr(f'{bank_cnd}.operation', 2)
        pm.setAttr(f'{bank_cnd}.colorIfFalseR', 0)
        pm.connectAttr(f'{ctrl}.bank', f'{bank_cnd}.firstTerm')
        pm.connectAttr(f'{ctrl}.bank', f'{bank_cnd}.colorIfFalseG')
        pm.connectAttr(f'{ctrl}.bank', f'{bank_cnd}.colorIfTrueR')
        pm.connectAttr(f'{bank_cnd}.outColorR', f'{bank_in_jnt}.rotateZ')
        pm.connectAttr(f'{bank_cnd}.outColorG', f'{bank_out_jnt}.rotateZ')

        # connections
        self.pymel_limb.connect_multi_element(toe_null, sys_attr)
        self.pymel_limb.connect_multi_element(toe_null_null, sys_attr)
        self.pymel_limb.connect_multi_element(tip_null, sys_attr)
        self.pymel_limb.connect_multi_element(fr_heel_cnd, sys_attr)
        self.pymel_limb.connect_multi_element(const_50, sys_attr)
        self.pymel_limb.connect_multi_element(fr_set_range, sys_attr)
        self.pymel_limb.connect_multi_element(fr_set_range2, sys_attr)
        self.pymel_limb.connect_multi_element(fr_tip_cnd, sys_attr)
        self.pymel_limb.connect_multi_element(fr_tip_minus, sys_attr)
        self.pymel_limb.connect_multi_element(bank_cnd, sys_attr)

    def _rev_foot_rig(self):
        """
        Rig the Reverse foot
        """
        leg_limb = self.parent_pymel_limb.get_parent().get_parent()
        # create the reverse foot chain
        guides_list = self.pymel_limb.get_guide_joints()
        guides_list.reverse()
        guides_list.append(self.parent_pymel_limb.get_guide_joints()[0])
        guides_list.append(
            self.parent_pymel_limb.get_parent().get_guide_joints()[0])
        self._create_skin_joints(guides_list=guides_list, suffix='_rv_foot_jnt',
                                 reorient=False, match_orient=False)

        # create the IK chain
        ik_guides_list = [
            self.parent_pymel_limb.get_parent().get_guide_joints()[0],
            self.parent_pymel_limb.get_guide_joints()[0],
            self.pymel_limb.get_guide_joints()[0]]
        self._create_skin_joints(guides_list=ik_guides_list, suffix='_ik_jnt',
                                 attr=AttributesEnum.IK_JOINTS,
                                 match_orient=False)

        # and the FK chain
        self._create_skin_joints(guides_list=ik_guides_list, suffix='_fk_jnt',
                                 attr=AttributesEnum.IK_SNAP)

        ik_jnt_attr = AttributesEnum.IK_JOINTS
        jnt_attr = AttributesEnum.SKIN_JOINTS
        sys_attr = AttributesEnum.SYSTEM_NODES
        ik_ctrl_attr = AttributesEnum.IK_ANIMS
        fk_ctrl_attr = AttributesEnum.FK_ANIMS
        ik_snap_attr = AttributesEnum.IK_SNAP
        ik_attr = AttributesEnum.IK
        fk_attr = AttributesEnum.FK

        # resize the traj and pos ctrl
        foot_x_value = pm.xform(guides_list[0],
                                q=True, ws=True, t=True)[0]
        controller_scale = (foot_x_value, 1, foot_x_value)
        LOGGER.info(f'Setting scale {controller_scale} in controllers shape')
        for root_controller in self.pymel_limb.root.get_anims():
            _set_shape_scale(root_controller.getShape(), controller_scale)
        # parent the chains to their system_grp
        system_grp = pm.group(em=True, n=f'{self.pymel_limb}_system_grp',
                              parent=self.global_system_grp)
        pm.parent(self.skin_joints[0], system_grp)
        pm.parent(self.ik_joints[0], system_grp)
        pm.parent(self.ik_snaps[0], system_grp)
        pm.scaleConstraint(self.global_scale_null, system_grp)

        # create the 2 IK
        pm.addAttr(self.pymel_limb, ln=ik_ctrl_attr, multi=True)
        ik_joints = self.pymel_limb.get_ik_joints()
        ik_toe = pm.ikHandle(sj=ik_joints[-2], ee=ik_joints[-1],
                             sol='ikSCsolver',
                             n=ik_joints[1].replace('_jnt', ''))
        self.pymel_limb.connect_multi_element(ik_toe[0], sys_attr)
        ik_foot_name = self.pymel_limb.get_connected_elements(
            ik_jnt_attr)[0].replace('_jnt', '')
        ik_foot = pm.ikHandle(sj=self.pymel_limb.get_connected_elements(
            ik_jnt_attr)[-3], ee=self.pymel_limb.get_connected_elements(
                        ik_jnt_attr)[-2], sol='ikSCsolver', n=ik_foot_name)
        self.pymel_limb.connect_multi_element(ik_foot[0], sys_attr)

        # create the constraints between the reverse foot and the other elements
        pm.parent(ik_foot[0], self.pymel_limb.get_connected_elements(
            jnt_attr)[-2])
        last_ik_leg_jnt = leg_limb.get_ik_joints()[-1]
        ik_leg_ctrl = leg_limb.get_ik_anims()[-1]
        pm.parentConstraint(
            last_ik_leg_jnt, self.pymel_limb.get_ik_joints()[0], mo=True)
        pm.parentConstraint(
            self.pymel_limb.get_skin_joints()[-1], ik_leg_ctrl, mo=True)

        # creating other rev_foot jnts for specific movments
        toe_jnt_base = self.pymel_limb.get_skin_joints()[-2]
        swing_jnt_name = toe_jnt_base.replace('_rv_foot_jnt',
                                              '_swing_rv_foot_jnt')
        swing_jnt = pm.joint(n=swing_jnt_name)
        pm.matchTransform(swing_jnt_name, toe_jnt_base, pos=True)
        toe_jnt_name = toe_jnt_base.replace('_rv_foot_jnt', '_tip_rv_foot_jnt')
        toe_jnt = pm.joint(n=toe_jnt_name)
        pm.matchTransform(toe_jnt_name, toe_jnt_base, pos=True)
        toetip_jnt_base = self.pymel_limb.get_skin_joints()[-3]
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
        self.pymel_limb.connect_multi_element(swing_jnt, jnt_attr)
        self.pymel_limb.connect_multi_element(toe_jnt, jnt_attr)
        self.pymel_limb.connect_multi_element(toetip_jnt, jnt_attr)

        # create ik ctrl
        ik_ctrl_name = f'{self.pymel_limb}_ik'

        # Get dimensions
        ik_ctrl_scale = get_dimensions_from_joints(
            self.pymel_limb.get_connected_elements(jnt_attr))

        ik_ctrl = controller(
            core_name=ik_ctrl_name, line_width=2, shape_preset='Cube',
            scale=ik_ctrl_scale)
        set_auto_color([ik_ctrl])
        pm.xform(ik_ctrl, ws=True, matrix=pm.xform(ik_leg_ctrl, q=True, ws=True,
                                                   matrix=True))
        rv_foot_null = add_null(self.pymel_limb.get_skin_joints()[0])
        pm.parentConstraint(ik_ctrl, rv_foot_null, mo=True)
        ik_ctrl_null = add_null(ik_ctrl)
        ik_ctrl_grp = pm.group(em=True, p=self.global_anim_grp,
                               n=f'{ik_ctrl}_grp')
        pm.scaleConstraint(self.global_scale_null, ik_ctrl_grp)
        pm.parent(ik_ctrl_null, ik_ctrl_grp)
        self.pymel_limb.connect_multi_element(ik_ctrl, ik_ctrl_attr)
        self.pymel_limb.connect_multi_element(ik_ctrl_null, sys_attr)
        pm.connectAttr(f'{self.pymel_limb}.{ik_attr}',
                       f'{ik_ctrl_null}.visibility')

        # fk ctrl and constraints
        pm.addAttr(self.pymel_limb, ln=fk_ctrl_attr, multi=True)
        toe_fk_jnt = self.pymel_limb.get_connected_elements(ik_snap_attr)[1]
        toe_fk_ctrl_name = self.pymel_limb.get_connected_elements(
            ik_snap_attr)[1].replace('_jnt', '')
        toe_fk_ctrl = controller(
            core_name=toe_fk_ctrl_name, shape_preset='Circle')
        guide_jnt = self.parent_pymel_limb.get_guide_joints()[0]
        update_items_shape([toe_fk_ctrl], guide_jnt, line_width=2)
        set_auto_color([toe_fk_ctrl])
        pm.xform(toe_fk_ctrl, ws=True,
                 matrix=pm.xform(toe_fk_jnt, q=True, ws=True, matrix=True))
        pm.parent(toe_fk_ctrl,
                  leg_limb.get_connected_elements(fk_ctrl_attr)[-1])
        toe_fk_null = add_null(toe_fk_ctrl)
        pm.parentConstraint(toe_fk_ctrl, toe_fk_jnt, mo=True)
        self.pymel_limb.connect_multi_element(toe_fk_ctrl, fk_ctrl_attr)
        self.pymel_limb.connect_multi_element(toe_fk_null, sys_attr)

        # constraints with skin chain and switch
        toe_skin = self.parent_pymel_limb.get_connected_elements(
            jnt_attr)[-1]
        toe_ik_jnt = self.pymel_limb.get_connected_elements(ik_jnt_attr)[1]
        constr = pm.parentConstraint(toe_fk_jnt, toe_skin, mo=True)
        last_attr = pm.listAttr(constr)[-1]
        pm.connectAttr(f'{self.pymel_limb}.{fk_attr}', f'{constr}.{last_attr}')
        pm.parentConstraint(toe_ik_jnt, toe_skin, mo=True)
        last_attr = pm.listAttr(constr)[-1]
        pm.connectAttr(f'{self.pymel_limb}.{ik_attr}', f'{constr}.{last_attr}')

        self._create_foot_attr(ik_ctrl, jnt_attr, sys_attr)

    def _link_ikfk_from_parent(self):
        """
        Connect ik-fk attribute in order to inherit ik-fk state from parent
        """
        try:
            parent_ik_attr = self.parent_pymel_limb.get_ik()
            for attr in (IK, FK):
                pm.addAttr(self.pymel_limb, ln=attr)
                pm.connectAttr(f'{self.parent_pymel_limb}.{attr}',
                               f'{self.pymel_limb}.{attr}')
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))
            return
