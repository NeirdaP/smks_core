import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.create import controller
from smks_core.utils.maya.bounding_boxes import get_dimensions_from_joints
from smks_core.rigging.update_item_shape import _set_shape_scale
from smks_core.rigging.update_item_shape import update_items_shape
from smks_core.rigging.display import set_auto_color
from smks_core.rigging.rig_tools import add_null
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder


class SoleRigBuilder(IkRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(SoleRigBuilder, self).__init__(pymel_limb, limb_settings)
        self.controller_names = ['heel', 'in', 'out', 'tip']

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
        ik_ctrl_attr = AttributesEnum.IK_CONTROLLERS
        fk_ctrl_attr = AttributesEnum.FK_CONTROLLERS
        ik_snap_attr = AttributesEnum.IK_SNAP
        ik_attr = AttributesEnum.IK
        fk_attr = AttributesEnum.FK

        # resize the traj and pos ctrl
        foot_x_value = pm.xform(guides_list[0],
                                q=True, ws=True, t=True)[0]
        controller_scale = (foot_x_value, 1, foot_x_value)
        LOGGER.info(f'Setting scale {controller_scale} in controllers shape')
        for root_controller in self.pymel_limb.root.get_controllers():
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
        ik_leg_ctrl = leg_limb.get_ik_controllers()[-1]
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

    def _create_reverse_joints(self):
        """
        Create ik joints in the reverse order than other builders,
        from tip_guide, to base_guide_joint.
        """
        parent = self._get_best_ik_joint_parent()
        guide_transforms = list(self.guide_joints)
        guide_transforms.append(self.tip_guide)
        guide_transforms.reverse()
        for joint, name in zip(guide_transforms, self.controller_names):
            position = pm.xform(joint, q=True, ws=True, t=True)
            parent = self._create_ik_joint(name=name,
                                           parent=parent)
            LOGGER.info(f'Created reverse_joint {parent} from {joint}')
            pm.xform(parent, ws=True, t=position)
            pm.xform(parent, ws=True, ro=self.aim_vector)

    @staticmethod
    def _get_limb_ik_handles(pymel_limb):
        """
        Get a list of limb's ik handles
        :param pymel_limb: limb to get ik handles from.
        :type pymel_limb: PymelLimb
        :return: list of ik handles if any, or empty list.
        :rtype: list
        """
        LOGGER.info(f'pymel_limb: {pymel_limb}')
        try:
            ik_handles = pymel_limb.get_ik_handles()
            LOGGER.info(f'ik_handles: {ik_handles}')
            return ik_handles
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.error(str(e))
            return []

    def _recursive_get_parent_ik_handles(self, pymel_limb):
        """
        Recursively return a list of ik_handles from given pymel_limb,
        up to every parent that has at least one. Recursion stops at the
        first limb that has none.
        :param pymel_limb: starting pymel_limb
        :type pymel_limb: PymelLimb
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: list
        """
        LOGGER.info(f'Getting ik handles from {pymel_limb}...')
        ik_handles = self._get_limb_ik_handles(pymel_limb)
        if not ik_handles:
            return ik_handles
        parent_pymel_limb = pymel_limb.getParent()
        if parent_pymel_limb:
            ik_handles.extend(
                self._recursive_get_parent_ik_handles(parent_pymel_limb))
        return ik_handles

    def _get_all_parent_ik_handles(self):
        all_parent_ik_handles = self._recursive_get_parent_ik_handles(
            self.parent_pymel_limb)
        LOGGER.info(f'all_parent_ik_handles: {all_parent_ik_handles}')

    def _recursive_get_parent_last_ik_controller(self, pymel_limb):
        """
        Recursively return a list of ik controllers, starting from given
        pymel_limb, all the way up to the root of the hierarchy. Recursion
        stops at the first limb that has non.
        :param pymel_limb: starting pymel_limb
        :type pymel_limb: PymelLimb
        :return: list of last ik controllers
        :rtype: list
        """
        LOGGER.info(f'Getting last ik controllers from {pymel_limb}...')
        try:
            ik_controller = pymel_limb.get_ik_controllers()[-1]
            if not ik_controller:
                return None
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))
            return None

        parent_pymel_limb = pymel_limb.getParent()
        ik_controllers = [ik_controller, ]
        if parent_pymel_limb:
            parent_ik_controllers = \
                self._recursive_get_parent_last_ik_controller(parent_pymel_limb)
            if parent_ik_controllers:
                ik_controllers.extend(parent_ik_controllers)
        return ik_controllers

    def _connect_all_parent_ik_controllers(self):
        all_parent_ik_controllers = \
            self._recursive_get_parent_last_ik_controller(
                self.parent_pymel_limb)
        LOGGER.info(f'all_parent_ik_controllers: {all_parent_ik_controllers}')
        parent = self.ik_controllers[-1]
        for ik_controller in all_parent_ik_controllers:
            null = ik_controller.getParent()
            null.setParent(parent)
            parent = ik_controller

    @staticmethod
    def _get_sole_labels_from_guides(guide_transforms):
        positions = [pm.xform(guide, q=True, ws=True, t=True) for guide in
                     guide_transforms]
        x_positions = [x for x, y, z in positions]
        y_positions = [y for x, y, z in positions]
        z_positions = [z for x, y, z in positions]
        names = {}
        for guide, position in zip(guide_transforms, positions):
            x, y, z = position
            if x == min(x_positions):
                names[guide] = 'in'
            elif x == max(x_positions):
                names[guide] = 'out'
            elif z == min(z_positions):
                names[guide] = 'heel'
            elif z == max(z_positions):
                names[guide] = 'tip'
        return names

    def _create_sole_controllers(self):
        """
        Create anim controllers for every guide_joint the limb has

        """
        guide_transforms = list(self.guide_joints)
        guide_transforms.append(self.tip_guide)
        guide_transforms.reverse()

        sole_dict = self._get_sole_labels_from_guides(guide_transforms)

        parent = self.global_anim_grp
        for guide in guide_transforms:
            kwargs = {'matrix': pm.xform(guide, q=True, ws=True,
                                         matrix=True)}
            name = sole_dict.get(guide)
            null = self._create_null(name, parent=parent, **kwargs)
            ctrl = self._create_ik_controller(name, parent=null, **kwargs)
            # self._duplicate_guide_jnt_shape(guide_jnt, ctrl)
            LOGGER.info(f'Updating null\'s {null} position from guide_jnt'
                        f' {guide}...')
            pm.xform(null, ws=True, ro=self.aim_vector)

            # pm.parentConstraint(controller, self.skin_joints[i])
            parent = ctrl

    def _connect_sole_controllers(self):
        """
        Connect each fk controller either to corresponding skin_joint,
        if not already receiving connections, or to corresponding fk_joint (
        my occur if IK Rig has been built).
        :raises:
            RuntimeError: if no target can be identified for a particular
            fk_controller.
        """
        for ctrl, joint in zip(self.ik_controllers, self.ik_joints):
            pm.parentConstraint(ctrl, joint)
            pm.scaleConstraint(ctrl, joint)

    # def _create_ik_tip_joint(self):
    #     """
    #     Create an ik tip joint based on tip_guide's position.
    #     """
    #     LOGGER.info(f'Creating tip_joint for limb {self.pymel_limb}...')
    #     source_joints = self.ik_joints
    #     parent = source_joints[-1]
    #     matrix = pm.xform(self.tip_guide, q=True, ws=True, matrix=True)
    #     kwargs = {'name': 'tip', 'parent': parent, 'matrix': matrix}
    #     self.tip_joint = self._create_base_joint(**kwargs)
    #     tip_joint = self.tip_joint
    #     pm.makeIdentity(tip_joint, t=False, r=True, s=True, apply=True)
    #     tip_joint.jo.set(0, 0, 0)
    #     tip_joint.r.set(0, 0, 0)
    #     LOGGER.info(f'{self.pymel_limb} tip_joint: {self.tip_joint}')

    def _create_reverse_ik_tip_anim(self):
        """
        Create a controller for last ik_joint and parent all the limb's ik
        handles to it.
        """
        joint = self.ik_joints[-1]
        radius = joint.radius.get()
        matrix = pm.xform(joint, q=True, ws=True, matrix=True)
        ik_tip_anim_null = self._create_null(
            'reverse_ik',
            parent=self.ik_controllers[-1],
            matrix=matrix)
        ik_tip_anim = self._create_ik_controller(
            'reverse_ik', shape_preset='Square', parent=ik_tip_anim_null,
            matrix=matrix, scale=[radius, ] * 3)
        # pm.parent(self.parent_pymel_limb.get_ik_controllers(), ik_tip_anim)

    def build(self):
        self._pre_build()
        # self._create_reverse_joints()
        self._create_sole_controllers()
        # self._create_reverse_ik_tip_anim()
        self._parent_followers_ik_handles()

        # self._connect_sole_controllers()
        # self._get_all_parent_ik_handles()

        self._connect_all_parent_ik_controllers()

        # self._link_ikfk_from_parent()
        # self._rev_foot_rig()

        self._post_build()
