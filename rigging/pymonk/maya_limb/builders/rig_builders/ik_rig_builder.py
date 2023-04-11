from maya import mel
import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.utils.maya import AXES
from smks_core.rigging.connections import unlocked_connect_attr
from smks_core.rigging.pymonk.maya_limb.pymel_limb_decorators import \
    unlock_pymel_limb
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    JointChainTooShortError
from smks_core.rigging.shapes_lib import ShapePresets

from smks_core.utils.maya.attributes import XFORM_ATTRIBUTES
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.axes import get_axis_from_vector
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
IK_CONTROLLERS = AttributesEnum.IK_ANIMS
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

    system_grp = item_limb_property('system_grp', None)
    ik_anim_grp = item_limb_property('ik_anim_grp', None)
    switch_anim = item_limb_property('switch_anim', None)
    fk_pv = item_limb_property('fk_pv', None)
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
            return self.fly_controller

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
                                             parent=self.fly_controller,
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
            AttributesEnum.CHILDREN_CONTROLLERS_ANCHOR,
            parent=self.fly_controller,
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

    def _get_length_attr(self, start_transform, end_transform, i):
        """
        Create a measure dimension tool from start_transform to end_transform
        and return the new distance attribute.
        :param start_transform:
        :type start_transform:
        :param end_transform:
        :type end_transform:
        :return: distance attribute that dynamically expresses the distance
        between start_transform and end_transform
        :rtype: pm.Attribute
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Getting length attribute from...')
        LOGGER.info(f'{ind.nt(1)}start_transform: {start_transform}')
        LOGGER.info(f'{ind.nt(1)}end_transform: {end_transform}')
        label = f'length{i}'
        if i == -1:
            label = f'total_length'
        distance_node = self._create_node('distanceBetween', extra_part=label)
        pm.connectAttr(start_transform.worldMatrix[0], distance_node.inMatrix1)
        pm.connectAttr(end_transform.worldMatrix[0], distance_node.inMatrix2)
        return distance_node.distance

    def _get_default_scalable_length_attr(self, length_attr, i):
        """
        Multiply given length attr by a global scale attribute and return the
        output attribute
        :param length_attr: distanceBetween.distance attribute
        :type length_attr: pm.Attribute
        :param i: segment number
        :type i: int
        :return: scalable default length attribute
        :rtype: pm.Attribute
        """
        mult = self._create_node('multDoubleLinear',
                                 extra_part=f'global_scale_length{i}')
        mult.input1.set(length_attr.get())
        pm.connectAttr(self.global_scale_null.sy, mult.input2)
        return mult.output

    def _get_stretch_ratio_attr(self, length_attr, default_length_attr, i):
        """
        Creates nodes to divide given length_attr's value, by given
        total_length value and return the resulting value attribute.
        :param length_attr: length attribute (e.g.: shoulder to elbow,
        elbow to wrist, hip to knee, etc...)
        :type length_attr: pm.Attribute
        :param default_length_attr: default length when not squashed or
        stretched.
        :type default_length_attr: pm.Attribute
        :return: new stretch_ratio attribute
        :rtype: pm.Attribute
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Getting stretch ratio attribute from...')
        LOGGER.info(f'{ind.nt(1)}length_attr: {length_attr}')
        LOGGER.info(f'{ind.nt(1)}default_length_attr: {default_length_attr}')
        md = self._create_node('multiplyDivide', extra_part=f'stretch_ratio{i}')
        md.operation.set(2)  # set to divide mode
        pm.connectAttr(length_attr, md.input1X)
        pm.connectAttr(default_length_attr, md.input2X)
        return md.outputX

    def _connect_stretch_ratio_attr(self, joint, stretch_ratio_attr,
                                    mass_conservation_attr):
        """
        Connect given stretch_ratio_attr into on scale of given joint and
        given mass_compensation_attr into the other two scales.
        :param joint: joint to be scale
        :type joint: pm.nt.Joint
        :param stretch_ratio_attr: stretch ratio attribute
        :type stretch_ratio_attr: pm.Attribute
        :param mass_conservation_attr: mass compensation attribute
        :type mass_conservation_attr: pm.Attribute
        :return:
        :rtype:
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Connecting stretch ratio attribute...')
        LOGGER.info(f'{ind.nt(1)}joint: {joint}')
        LOGGER.info(f'{ind.nt(1)}stretch_ratio_attr: {stretch_ratio_attr}')
        LOGGER.info(f'{ind.nt(1)}mass_compensation_attr: '
                    f'{mass_conservation_attr}')
        axis_name = get_axis_from_vector([abs(_) for _ in self.aim_vector])
        stretch_attr = pm.Attribute(f'{joint}.s{axis_name}')
        pm.connectAttr(stretch_ratio_attr, stretch_attr)
        axes_left = list(AXES)
        axes_left.pop(axes_left.index(axis_name))
        LOGGER.info(f'axes_left: {axes_left}')
        for mass_conservation_axis in axes_left:
            conservation_attr = pm.Attribute(
                f'{joint}.s{mass_conservation_axis}')
            pm.connectAttr(mass_conservation_attr, conservation_attr)

    def _get_mass_conservation_attr(self, stretch_ratio_attr, i):
        """
        Create node to calculate the mass_conservation value from given
        stretch_ratio_attr and return its resulting value attribute, such as
        f(x) = 1/√x
        :param stretch_ratio_attr:
        :type stretch_ratio_attr:
        :param i: index
        :type i: int
        :return: mass conservation attribute that compensate the volume lost
        proportionally to given stretch attr's value.
        :rtype: pm.Attribute
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Getting mass conservation attribute...')
        LOGGER.info(f'{ind.nt(1)}stretch_ratio_attr: {stretch_ratio_attr}')
        # get sqrt
        sqrt_md = self._create_node('multiplyDivide', extra_part=f'sqrt{i}')
        sqrt_md.operation.set(3)  # set to power
        pm.connectAttr(stretch_ratio_attr, sqrt_md.input1X)
        sqrt_md.input2X.set(0.5)  # pow 0.5 for square root

        # get inverse
        inv_md = self._create_node('multiplyDivide', extra_part=f'inv{i}')
        inv_md.operation.set(2)  # set to divide
        inv_md.input1X.set(1)  # 1/x for inverse
        pm.connectAttr(sqrt_md.outputX, inv_md.input2X)

        mass_conservation_attr = inv_md.outputX
        LOGGER.info(f'{ind.nt(1)}mass_conservation_attr: '
                    f'{mass_conservation_attr}')
        return mass_conservation_attr

    def _add_stretch_and_squash(self):
        """
        Add stretch feature on the ik limb.
        :return:
        :rtype:
        """
        ik_joints = self.ik_joints
        ik_handle = self.ik_handles[0]
        chain_length = len(ik_joints)
        if len(ik_joints) > 3:
            raise IndexError(f'Expected a 3 joints chain, got {chain_length}.')
        total_length_attr = self._get_length_attr(ik_joints[0], ik_handle, -1)

        for i, (start_jnt, end_jnt) in \
                enumerate((ik_joints[:2], ik_joints[1:])):
            length_attr = self._get_length_attr(start_jnt, end_jnt, i)
            default_length_attr = self._get_default_scalable_length_attr(
                length_attr, i)
            stretch_ratio_attr = self._get_stretch_ratio_attr(
                length_attr, default_length_attr, i)
            mass_conservation_attr = self._get_mass_conservation_attr(
                stretch_ratio_attr, i)
            self._connect_stretch_ratio_attr(start_jnt,
                                             stretch_ratio_attr,
                                             mass_conservation_attr)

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

        self._add_stretch_and_squash()

        try:
            self._create_pole_vectors()
        except JointChainTooShortError as e:
            LOGGER.warning(str(e))

        self._blend_joint_chains()
        self._create_anim_set(attributes=(AttributesEnum.IK_ANIMS,))
        self._post_build()

    def delete(self):
        pass
