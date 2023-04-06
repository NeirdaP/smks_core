from maya import mel
import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.connections import unlocked_connect_attr
from smks_core.rigging.pymonk.maya_limb.pymel_limb_decorators import \
    unlock_pymel_limb
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    JointChainTooShortError
from smks_core.rigging.shapes_lib import ShapePresets

from smks_core.utils.maya.attributes import XFORM_ATTRIBUTES
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.xforms import get_distance_between_items

from smks_core.rigging.constraint_switches import add_constraint_switch

from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder\
    import BaseRigBuilder


IK = AttributesEnum.IK
IK_SNAP = AttributesEnum.IK_SNAP
IK_JOINTS = AttributesEnum.IK_JOINTS
IK_CONTROLLERS = AttributesEnum.IK_CONTROLLERS
FK = AttributesEnum.FK
SYSTEM_NODES = AttributesEnum.SYSTEM_NODES
IK_HANDLES = AttributesEnum.IK_HANDLES


class IkRigBuilder(BaseRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    def __init__(self, pymel_limb, limb_settings):
        super(IkRigBuilder, self).__init__(pymel_limb, limb_settings)
        self._ik_attr = None

    @property
    def ik_attr(self):
        if not self._ik_attr:
            self._ik_attr = self.pymel_limb.get_attribute(IK)
        return self._ik_attr

    @property
    def skin_joints(self):
        return self.pymel_limb.get_skin_joints()

    @property
    def ik_joints(self):
        return self.pymel_limb.get_ik_joints()

    @property
    def ik_controllers(self):
        return self.pymel_limb.get_ik_controllers()

    @property
    def parent_ik_controllers(self):
        return self.parent_pymel_limb.get_ik_controllers()

    @property
    def ik_snaps(self):
        return self.pymel_limb.get_connected_elements(IK_SNAP)

    @property
    def ik_handles(self):
        return self.pymel_limb.get_ik_handles()

    @property
    def extended_skin_joints(self):
        return self.get_limb_extended_skin_joints(self.pymel_limb)

    system_grp = item_limb_property('system_grp', None)
    ik_anim_grp = item_limb_property('ik_anim_grp', None)
    switch_anim = item_limb_property('switch_anim', None)
    fk_pv = item_limb_property('fk_pv', None)
    tip_joint = item_limb_property('tip_joint', None)
    children_controllers_anchor = item_limb_property(
        'children_controllers_anchor', None)

    def _get_best_ik_joint_parent(self):
        """
        Return the best suitable joint parent from parent_pymel_limb.
        :return:
        :rtype:
        """
        try:
            parent_pymel_limb = self.parent_pymel_limb
        except Exception as e:
            LOGGER.warning(str(e))
            return self.global_system_grp
        try:
            return parent_pymel_limb.get_ik_joints()[-1]
        except (pm.MayaAttributeError, IndexError) as e:
            LOGGER.warning(str(e))
        return self._get_best_skin_joint_parent()

    def _get_parent_ik_anim_grp(self):
        """
        Recursively return the first ik_anim_grp found from self.pymel_limb,
        up all of its ancestors.
        :return: first ik_anim_grp found in self.pymel_limb's ancestors.
        :rtype: pm.nt.Transform
        """
        LOGGER.info(f'Getting ik_anim_grp from {self.pymel_limb}\'s parent...')
        parent_pymel_limb = self.parent_pymel_limb
        try:
            return parent_pymel_limb.get_connected_element(
                AttributesEnum.IK_ANIM_GRP)
        except Exception as e:
            LOGGER.warning(str(e))
            return self.global_anim_grp

    def _create_groups(self):
        """
        Create self.ik_anim_grp and self.system_grp.
        """
        # parent = self.global_anim_grp
        # try:
        #     parent_ik_controllers = self.parent_ik_controllers
        #     if parent_ik_controllers:
        #         parent = parent_ik_controllers[-1]
        # except pm.MayaAttributeError as e:
        #     LOGGER.warning(str(e))
        parent = self._get_parent_ik_anim_grp()

        self.ik_anim_grp = self._create_group(name='ik_anim', parent=parent)
        self.system_grp = self._create_group(name='system',
                                             parent=self.global_system_grp)
        pm.connectAttr(self.ik_attr, self.ik_anim_grp.visibility)

    def _create_fk_controllers(self):
        """
        Create anim controllers for every guide_joint the limb has

        """
        if self.parent_pymel_limb is None:
            parent = None
        elif not self.parent_controllers:
            # self.init_anim_grp()
            parent = self.global_anim_grp
        else:
            parent = self.parent_controllers[-1]
        for i, guide_jnt in enumerate(self.guide_joints):
            controller = self._create_controller(
                str(i + 1), parent=parent, matrix=pm.xform(guide_jnt, q=True,
                                                           ws=True,
                                                           matrix=True))
            self._duplicate_guide_jnt_shape(guide_jnt, controller)

            # pm.parentConstraint(controller, self.fk_joints[i])
            parent = controller

    def _create_tip_joint(self):
        """
        Create an ik tip joint based on tip_guide's position.
        """
        LOGGER.info(f'Creating tip_joint for limb {self.pymel_limb}...')
        source_joints = self.skin_joints
        parent = source_joints[-1]
        matrix = pm.xform(self.tip_guide, q=True, ws=True, matrix=True)
        kwargs = {'name': 'tip', 'parent': parent, 'matrix': matrix}
        self.tip_joint = self._create_base_joint(**kwargs)
        tip_joint = self.tip_joint
        pm.makeIdentity(tip_joint, t=False, r=True, s=True, apply=True)
        tip_joint.jo.set(0, 0, 0)
        tip_joint.r.set(0, 0, 0)
        LOGGER.info(f'{self.pymel_limb} tip_joint: {self.tip_joint}')

    def _create_kinematics_joints(self, ik=False):
        """
        Create both ik and fk joint chains base on skin_joints and also
        tip_guide's position.
        :param ik: True for creating ik joint chain, False for fk joint chain.
        :type ik: bool
        """

        # parent = self.extended_skin_joints[0].getParent()

        if ik:
            parent = self._get_best_ik_joint_parent()
        else:
            parent = self._get_best_fk_joint_parent()

        joints = []
        for i, joint in enumerate(self.extended_skin_joints):
            matrix = pm.xform(joint, q=True, ws=True, matrix=True)
            radius = joint.radius.get()
            LOGGER.info(f'Getting radius {radius} from joint {joint}...')
            kwargs = {'name': str(i + 1), 'parent': parent, 'matrix': matrix,
                      'radius': radius}
            if ik:
                joint = self._create_ik_joint(**kwargs)
            else:
                parent = kwargs.get('parent')
                LOGGER.info(f'parent: {parent} {type(parent)}')
                joint = self._create_fk_joint(**kwargs)
            pm.makeIdentity(joint, t=False, r=True, s=True, apply=True)
            parent = joint
            LOGGER.info(f'{i} joint: {joint} (radius: {joint.radius.get()})')
            joints.append(joint)

    def _create_pole_vectors(self):
        self._create_fk_pv()
        self._create_ik_pv()

    def _create_fk_pv(self):
        """Create a fake pole vector bound to an fk chain."""
        joints = self.fk_joints
        pymel_limb = self.pymel_limb
        aim_vector = self.aim_vector
        up_vector = self.up_vector

        if len(joints) < 3:
            raise JointChainTooShortError(f'Expected at least 3 fk_joints on '
                                          f'{pymel_limb} to create fk_pv '
                                          f'from, got: {len(joints)}.')
        base_jnt = joints[0]
        mid_jnt = joints[1]
        tip_jnt = joints[2]
        # length1 = pm.Attribute(f'{mid_jnt}.t{self.abs_aim_vector_name}').get()
        # length2 = pm.Attribute(f'{tip_jnt}.t{self.abs_aim_vector_name}').get()
        length1 = get_distance_between_items(base_jnt, mid_jnt)
        length2 = get_distance_between_items(mid_jnt, tip_jnt)

        # make a 3d scale vector from radius
        scale_factor = (mid_jnt.radius.get(), ) * 3

        mid_loc = self._create_locator('fk_middle', parent=self.system_grp)
        self.fk_pv = self._create_pole_vector('fk', parent=mid_loc)
        fk_pv = self.fk_pv

        pm.xform(mid_loc, ws=True,
                 matrix=pm.xform(base_jnt, q=True, ws=True, matrix=True))

        pt_const = pm.pointConstraint(base_jnt, tip_jnt, mid_loc)
        weight_aliases = pm.pointConstraint(pt_const, q=True, wal=True)
        LOGGER.debug('weight_aliases:')
        for alias, weight in zip(weight_aliases, [abs(length2), abs(length1)]):
            LOGGER.debug(f'- {alias}: {weight}')
            alias.set(weight)

        pm.aimConstraint(mid_jnt, mid_loc, w=1,
                         aimVector=aim_vector,
                         upVector=up_vector,
                         worldUpType='object',
                         worldUpObject=joints[0],
                         mo=False)

        fk_pv.t.set([(length1 + length2) * _ for _ in aim_vector])
        for shape in fk_pv.getShapes(type='locator'):
            shape.localScale.set(*scale_factor)

    @unlock_pymel_limb
    def _connect_switch_attributes(self):
        """
        Connect the ik attribute from switch_anim to pymel_limb's.
        """
        for attr, lock in ((IK, False), (FK, True)):
            self.pymel_limb.connect_attr(f'{self.switch_anim}.{attr}', attr,
                                         lock_source=lock,
                                         lock_destination=lock)

    def _create_switch_anim(self):
        base_skin_joint = self.skin_joints[0]

        base_skin_joint_radius = base_skin_joint.radius.get()
        scale = [base_skin_joint_radius, ] * 3
        matrix = pm.xform(base_skin_joint, q=True, ws=True, matrix=True)

        switch_anim_null = self._create_null('switch',
                                             parent=self.parent_controllers[-1],
                                             matrix=matrix)
        self.switch_anim = self._create_ik_controller('switch',
                                                      shape_preset='Square',
                                                      parent=switch_anim_null,
                                                      matrix=matrix,
                                                      scale=scale)
        switch_anim = self.switch_anim
        # lock transform attributes
        for attr in XFORM_ATTRIBUTES:
            pm.setAttr(f'{switch_anim}.{attr}', cb=False, l=True)

        for attr in (IK, FK):
            add_attr(switch_anim, 'double', ln=attr, min_value=0, max_value=1)

        # switch_null = rig_tools.add_null(self.switch_ctrl)
        self._connect_switch_attributes()

    def _create_ik_tip_anim(self):
        """
        Create a controller for last ik_joint and parent all the limb's ik
        handles to it.
        """
        joint = self.ik_joints[-1]
        radius = joint.radius.get()
        matrix = pm.xform(joint, q=True, ws=True, matrix=True)
        ik_tip_anim_null = self._create_null('ik',
                                             parent=self.global_anim_grp,
                                             matrix=matrix)
        ik_tip_anim = self._create_ik_controller(
            'ik', shape_preset='Square', parent=ik_tip_anim_null,
            scale=[radius, ] * 3, matrix=matrix)
        pm.parentConstraint(ik_tip_anim, joint)

    def _rig_fk_attr(self):
        """
        Add an "fk" attribute that reverses the ik attribute
        """
        reverse = self._create_node('reverse', extra_part='ik')
        pm.connectAttr(self.ik_attr, reverse.inputX)
        unlocked_connect_attr(reverse.outputX, f'{self.switch_anim}.{FK}')

    def _create_ik_handle(self):
        """
        Create an ikHandle on self.ik_joints
        """
        # create the IK
        name = self._get_name('ikHandle')
        ik_joints_amount = len(self.ik_joints)
        solver = None
        if ik_joints_amount == 2:
            solver = 'ikSCsolver'
        elif ik_joints_amount == 3:
            solver = 'ikRPsolver'
        elif ik_joints_amount > 3:
            mel.eval('ikSpringSolver;')
            solver = 'ikSpringSolver'
        else:
            raise TypeError('Unable to define a proper type of Solver based '
                            f'on {ik_joints_amount} self.ik_joints.')

        LOGGER.info(f'pm.ikHandle(sj={self.ik_joints[0]}, '
                    f'ee={self.ik_joints[-1]}, solver={solver}, '
                    f'n=\'{name}\')')
        ik_handle, effector = pm.ikHandle(sj=self.ik_joints[0],
                                          ee=self.ik_joints[-1],
                                          solver=solver,
                                          n=name)
        pm.hide(ik_handle)
        self.pymel_limb.connect_multi_element(ik_handle, IK_HANDLES)

    def _create_ik_pv(self):
        """
        Create an ik pole vector controller base on FK PoleVector (self.fk_pv).
        """
        matrix = pm.xform(self.fk_pv, q=True, ws=True, matrix=True)
        radius = self.ik_joints[1].radius.get()
        LOGGER.info(f'Getting radius {radius} from self.ik_joints[1] '
                    f'{self.ik_joints[1]}.')
        pv_null = self._create_null(name='pv', matrix=matrix,
                                    parent=self.ik_anim_grp)
        self.pv_anim = self._create_ik_controller(
            name='pv', matrix=matrix, parent=pv_null, scale=[radius, ] * 3,
            shape_preset=ShapePresets.AXES_CTR)
        pm.poleVectorConstraint(self.pv_anim, self.ik_handles[0])

    def _create_ik_handle_anim(self):
        """
        Create a controller to drive the ikHandle.
        """
        matrix = pm.xform(self.ik_handle, q=True, ws=True, matrix=True)
        ik_anim_null = self._create_null(name='ik', matrix=matrix,
                                         parent=self.ik_anim_grp)
        self.ik_anim = self._create_ik_controller(name='ik', matrix=matrix,
                                                  parent=ik_anim_null,
                                                  shape_preset='Square')
        ik_anim = self.ik_anim
        pm.pointConstraint(ik_anim, self.ik_handle)

    def _ik_fk_blend(self, ik_jnt, fk_jnt, skin_jnt, i):
        """
        Create a blendColor node to help switch between two source transforms to
        drive a third item's transforms.
        """
        for attr in 'trs':
            blend = self._create_node('blendColors',
                                      extra_part=f'{i}_{attr}_ik_fk')
            pm.connectAttr(f'{ik_jnt}.{attr}', blend.color1)
            pm.connectAttr(f'{fk_jnt}.{attr}', blend.color2)
            pm.connectAttr(blend.output, f'{skin_jnt}.{attr}', force=True)
            pm.connectAttr(self.ik_attr, blend.blender)

    def _blend_joint_chains(self):
        for i, (ik, fk, skin) in enumerate(
                zip(self.ik_joints, self.fk_joints, self.extended_skin_joints)):
            self._ik_fk_blend(ik, fk, skin, i)

    def _create_children_controllers_anchor(self):
        """
        Create a null that follows the last skin joint, so that controllers
        can parent to it and follow the limb, whether it's in Ik or Fk mode.
        Better to use on limbs without ik-fk switch, but with ik-fk parent.
        """
        tip_joint = self.skin_joints[-1]
        try:
            if self.tip_joint:
                tip_joint = self.tip_joint
        except pm.MayaAttributeError as e:
            LOGGER.warn(str(e))
        matrix = pm.xform(tip_joint, q=True, ws=True, matrix=True)
        self.children_controllers_anchor = self._create_null(
            'children_controllers_anchor', parent=self.global_anim_grp,
            matrix=matrix)
        pm.parentConstraint(tip_joint, self.children_controllers_anchor)

    @unlock_pymel_limb
    def _connect_follower_ik_attr(self, follower):
        follower_ik_attribute = follower.get_attribute(IK)
        if self.ik_attr not in pm.listConnections(follower_ik_attribute,
                                                  p=True):
            follower.connect_attr(IK, self.ik_attr)
        else:
            LOGGER.info(f'Ik connection of {follower_ik_attribute} ->'
                        f' {self.ik_attr} already made.')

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
            parent=self.global_anim_grp,
            matrix=matrix)
        ik_tip_anim = self._create_ik_controller(
            'reverse_ik', shape_preset='Square', parent=ik_tip_anim_null,
            matrix=matrix, scale=[radius, ] * 3)
        # pm.parent(self.parent_pymel_limb.get_ik_controllers(), ik_tip_anim)

    def _parent_followers_ik_handles(self):
        """
        Look through all follower limbs and parent their ik handle (if they
        have any) to the first controller.
        """
        first_controller = self.controllers[0]
        for follower in self.pymel_limb.get_followers():
            ik_handles = follower.get_ik_handles()
            if ik_handles:
                pm.select(cl=True)
                pm.parent(ik_handles, self.ik_controllers[-1])
            self._connect_follower_ik_attr(follower)

    def _add_constraint_switch(self, constraint_types=('parent', )):
        """
        Add a constraint switch system on first (fk) controller.
        """
        leaders_list = self._recursive_get_leaders_for_constraint_switch(
            self.parent_pymel_limb)
        control_object = self.controllers[0]
        constrained_items = control_object.getParent()
        add_constraint_switch(constraint_types=constraint_types,
                              leader_items=leaders_list,
                              constrained_items=[constrained_items],
                              control_object=self.controllers[0],
                              default_leader_index=2)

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

    def build(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        self._pre_build()
        self._init_global_groups()
        self._create_groups()
        self._create_tip_joint()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)
        for i, (fk, ik) in enumerate(zip(self.fk_joints, self.ik_joints)):
            LOGGER.info(f'    - {i}:')
            for _ in fk, ik:
                LOGGER.info(f'        - {i} {_} (radius: {_.radius.get()})')
        self._create_switch_anim()
        self._rig_fk_attr()
        self._create_ik_handle()

        try:
            self._create_pole_vectors()
        except JointChainTooShortError as e:
            LOGGER.warning(str(e))

        self._blend_joint_chains()
        self._post_build()

    def delete(self):
        pass
