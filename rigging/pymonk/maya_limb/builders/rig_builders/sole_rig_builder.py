import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.rigging.create import controller
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    SolePlacementError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.bounding_boxes import get_dimensions_from_joints, \
    get_items_bounding_box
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
    class SubPartsNames:
        HEEL = 'heel'
        IN = 'in'
        OUT = 'out'
        TIP = 'tip'

    def __init__(self, pymel_limb, limb_settings):
        super(SoleRigBuilder, self).__init__(pymel_limb, limb_settings)
        self.controller_names = (self.SubPartsNames.HEEL,
                                 self.SubPartsNames.IN,
                                 self.SubPartsNames.OUT,
                                 self.SubPartsNames.TIP)
        self.foot_ik_anim = self._recursive_get_foot_ik_anim(self.pymel_limb)
        self.guide_transforms = list(self.guide_joints)
        self.guide_transforms.append(self.tip_guide)
        self.guide_transforms.reverse()

    in_offset_null = item_limb_property('in_offset_null', None)
    out_offset_null = item_limb_property('out_offset_null', None)
    heel_offset_null = item_limb_property('heel_offset_null', None)
    tip_offset_null = item_limb_property('tip_offset_null', None)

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

    def _recursive_get_foot_ik_anim(self, pymel_limb):
        """
        Recursively return the first foot_ik_anim controller found from given
        pymel_limb, up to every parent.
        :param pymel_limb: starting pymel_limb
        :type pymel_limb: PymelLimb
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: list
        """
        LOGGER.info(f'Getting foot ik anim from {pymel_limb}...')
        try:
            return pymel_limb.get_connected_element(AttributesEnum.FOOT_IK_ANIM)
        except Exception as e:
            LOGGER.warning(str(e))
            return self._recursive_get_foot_ik_anim(pymel_limb.getParent())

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

    @classmethod
    def _get_sole_labels_from_guides(cls, guide_transforms):
        ind = Indent(0)
        positions = [pm.xform(guide, q=True, ws=True, t=True) for guide in
                     guide_transforms]
        LOGGER.info(f'positions: {positions}')
        abs_x_positions = []
        z_positions = []
        for i, position in enumerate(positions):
            LOGGER.info(f'{i}: {position}')
            x, y, z = position
            abs_x_positions.append(abs(x))
            z_positions.append(z)

        names = {}
        for guide_transform, position in zip(guide_transforms, positions):
            x, y, z = position
            LOGGER.info(f'{ind.nt(1)}guide_transform: {guide_transform}')
            LOGGER.info(f'{ind.nt(2)}x: {x}')
            LOGGER.info(f'{ind.nt(2)}y: {y}')
            LOGGER.info(f'{ind.nt(2)}z: {z}')

            LOGGER.info(f'{ind.nt(3)}Checking if x ({x}) == min('
                        f'abs_x_positions) ({min(abs_x_positions)})')
            if abs(x) == min(abs_x_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.IN

            LOGGER.info(f'{ind.nt(3)}Checking if x ({x}) == max(abs_x_positions)'
                        f' ({max(abs_x_positions)})')
            if abs(x) == max(abs_x_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.OUT

            LOGGER.info(f'{ind.nt(3)}Checking if z ({z}) == min(z_positions)'
                        f' ({min(z_positions)})')
            if z == min(z_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.HEEL

            LOGGER.info(f'{ind.nt(3)}Checking if z ({z}) == max(z_positions)'
                        f' ({max(z_positions)})')
            if z == max(z_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.TIP
        LOGGER.info(f'{ind.nt()}names dict:')
        for key, value in names.items():
            LOGGER.info(f'{ind.nt(1)}- {key}: {value}')

        if not len(names) == len(guide_transforms):
            raise SolePlacementError(f'Unable to clearly identify tip, heel, '
                                     f'in and out elements.')
        return names

    def _assign_to_variable(self, name, offset_null):
        """
        Assign offset_null item to one of the 4 Sub parts of the Sole,
        based on given name (in, out, heel or tip)
        :param name:
        :type name:
        :param offset_null:
        :type offset_null:
        :return:
        :rtype:
        """
        if name not in self.controller_names:
            raise NameError(f'Unable to identify sub part name {name}.')
        if name == self.SubPartsNames.IN:
            self.in_offset_null = offset_null
        elif name == self.SubPartsNames.OUT:
            self.out_offset_null = offset_null
        elif name == self.SubPartsNames.HEEL:
            self.heel_offset_null = offset_null
        elif name == self.SubPartsNames.TIP:
            self.tip_offset_null = offset_null

    def _create_sole_controllers(self):
        """
        Create anim controllers for every guide_joint the limb has

        """
        ind = Indent(0)

        guide_transforms = self.guide_transforms

        try:
            sole_dict = self._get_sole_labels_from_guides(guide_transforms)
        except SolePlacementError as e:
            raise SolePlacementError(f'{e}. Please verify {self.pymel_limb} '
                                     f'guides placement.')

        parent = self.global_anim_grp
        for guide in guide_transforms:
            kwargs = {'matrix': pm.xform(guide, q=True, ws=True,
                                         matrix=True)}
            LOGGER.info(f'{ind.nt(1)}Searching for key {guide} in sole_dict'
                        f' {sole_dict}')
            name = sole_dict.get(guide)
            LOGGER.info(f'{ind.nt(2)}name {name}.')
            null = self._create_null(name, parent=parent, **kwargs)
            offset_null = self._create_null(f'{name}_offset', parent=null,
                                            **kwargs)
            ctrl = self._create_ik_controller(name, parent=offset_null,
                                              **kwargs)
            # self._duplicate_guide_jnt_shape(guide_jnt, ctrl)
            LOGGER.info(f'Updating null\'s {null} position from guide_jnt'
                        f' {guide}...')
            pm.xform(null, ws=True, ro=self.aim_vector)

            # pm.parentConstraint(controller, self.skin_joints[i])
            parent = ctrl
            self._assign_to_variable(name, offset_null)

    def _update_foot_ik_anim_shape(self):
        guide_transforms = self.guide_transforms
        guide_transforms.append(self.foot_ik_anim)
        bbox = [-1, -1, -1, 1, 1, 1]
        LOGGER.info(f'bbox: {bbox} (before)')
        bbox = get_items_bounding_box(guide_transforms, include_shapes=False)
        LOGGER.info(f'bbox: {bbox} (after)')
        minx, miny, minz, maxx, maxy, maxz = bbox
        coordinates = (
            ((5, 9), (minx, miny, maxz)),
            ((6, 14), (minx, miny, minz)),
            ((3, 15), (minx, maxy, minz)),
            ((0, 4), (minx, maxy, maxz)),

            ((8, 10), (maxx, miny, maxz)),
            ((7, 13), (maxx, miny, minz)),
            ((2, 12), (maxx, maxy, minz)),
            ((1, 11), (maxx, maxy, maxz)),
        )
        for indexes, position in coordinates:
            vertices = [f'{self.foot_ik_anim}.cv[{i}]' for i in indexes]
            pm.xform(vertices, ws=True, t=position)

    def _create_and_connect_set_range(self, name, old_range, new_range, attr):
        old_min, old_max = old_range
        new_min, new_max = new_range
        set_range = self._create_node('setRange', extra_part=name)
        set_range.oldMinX.set(old_min)
        set_range.oldMaxX.set(old_max)
        set_range.minX.set(new_min)
        set_range.maxX.set(new_max)
        pm.connectAttr(attr, set_range.valueX)
        return set_range.outValueX

    def _create_and_connect_condition(self, attr_name, set_range_output,
                                      target, positive=True):
        LOGGER.info(f'positive: {positive}')
        LOGGER.info(f'target: {target}')
        sign = 'posi' if positive else 'nega'
        condition = self._create_node('condition',
                                      extra_part=f'{attr_name}_{sign}tive')
        pm.connectAttr(set_range_output, condition.firstTerm)
        condition.secondTerm.set(0)
        if positive:
            condition.operation.set(3)  # Greater or Equal
        else:
            condition.operation.set(4)  # Less Than
        pm.connectAttr(set_range_output, condition.colorIfTrueR)
        condition.colorIfFalseR.set(0)
        pm.connectAttr(condition.outColorR, target)

    def _create_sole_attributes(self):
        """

        :return:
        :rtype:
        """
        foot_ik_anim = self.foot_ik_anim
        add_attr(foot_ik_anim, 'separator', 'Foot')
        settings = (
            ('roll', (-100, 100), (-180, 180), (self.heel_offset_null.rx,
                                                self.tip_offset_null.rx)),
            ('bank', (-100, 100), (-180, 180), (self.out_offset_null.rz,
                                                self.in_offset_null.rz)),
        )
        for attr_name, old_range, new_range, targets in settings:
            if attr_name == 'bank' and \
                    self.pymel_limb.get_side_name() == PymonkEnum.RIGHT:
                targets = list(targets)
                targets.reverse()
                new_range = list(new_range)
                new_range.reverse()

            old_min, old_max = old_range
            attr = add_attr(foot_ik_anim, 'double', attr_name,
                            min_value=old_min,
                            max_value=old_max)
            set_range_output = self._create_and_connect_set_range(
                attr_name, old_range, new_range, attr)

            for i, target in enumerate(targets):
                self._create_and_connect_condition(
                    attr_name, set_range_output, target, positive=bool(i))

    def _connect_sole_offset_nulls(self):
        LOGGER.info(f'self.in_offset_null: {self.in_offset_null}')
        LOGGER.info(f'self.out_offset_null: {self.out_offset_null}')
        LOGGER.info(f'self.heel_offset_null: {self.heel_offset_null}')
        LOGGER.info(f'self.heel_offset_null: {self.heel_offset_null}')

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

    # def _create_reverse_ik_tip_anim(self):
    #     """
    #     Create a controller for last ik_joint and parent all the limb's ik
    #     handles to it.
    #     """
    #     joint = self.ik_joints[-1]
    #     radius = joint.radius.get()
    #     matrix = pm.xform(joint, q=True, ws=True, matrix=True)
    #     ik_tip_anim_null = self._create_null(
    #         'reverse_ik',
    #         parent=self.ik_controllers[-1],
    #         matrix=matrix)
    #     ik_tip_anim = self._create_ik_controller(
    #         'reverse_ik', shape_preset='Square', parent=ik_tip_anim_null,
    #         matrix=matrix, scale=[radius, ] * 3)
    #     # pm.parent(self.parent_pymel_limb.get_ik_controllers(), ik_tip_anim)

    def _parent_sole_controllers_to_foot_ik_anim(self):
        """
        Parent the first of ik sole controllers to foot_ik_anim controller.
        """
        null = self.ik_controllers[0].getParent().getParent()
        null.setParent(self.foot_ik_anim)

    def _rig_foot_ik_anim(self):
        self._parent_sole_controllers_to_foot_ik_anim()
        self._update_foot_ik_anim_shape()
        self._create_sole_attributes()
        self._connect_sole_offset_nulls()

    def build(self):
        self._pre_build()
        # self._create_reverse_joints()
        self._create_sole_controllers()
        self._parent_followers_ik_handles()
        self._rig_foot_ik_anim()

        # self._create_reverse_ik_tip_anim()

        # self._connect_sole_controllers()
        # self._get_all_parent_ik_handles()

        self._connect_all_parent_ik_controllers()

        # self._link_ikfk_from_parent()
        # self._rev_foot_rig()

        self._create_anim_set(attributes=(AttributesEnum.IK_ANIMS,))

        self._post_build()
