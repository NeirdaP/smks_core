import pymel.core as pm

from .ik_rig_builder import IkRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRigError
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum


class SoleRigBuilder(IkRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(SoleRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _rev_foot_rig(self, is_mirror=False):
        """
        Rig the Reverse foot
        :param is_mirror:
        :type is_mirror:
        :return:
        :rtype:
        """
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

    def _create_rig(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        super(SoleRigBuilder, self)._create_rig()
        if self.limb_type == PymonkEnum.SOLE:
            self._link_ikfk_from_parent()
            self._rev_foot_rig()
            if self.side_name == 'left':
                self._link_ikfk_from_parent(True)
                self._rev_foot_rig(True)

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
