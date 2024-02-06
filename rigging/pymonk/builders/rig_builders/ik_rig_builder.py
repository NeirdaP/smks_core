from maya import mel
import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.exceptions import AttributeNameError

from smks_core.rigging import DEFAULT_WORLD_UP_AXIS
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import \
    DoubleAttr
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.utils.maya.attributes import XFORM_ATTRIBUTES, add_attr
from smks_core.utils.maya.attributes.add import add_separator
from smks_core.utils.maya.attributes.duplicate import duplicate_attribute
from smks_core.utils.maya.axes import AXES, get_axis_from_vector
from smks_core.utils.maya.node_types import NodeTypes
from smks_core.utils.maya.xforms import get_distance_between_items

from smks_core.rigging.smart_create import get_matrix_from_position
from smks_core.rigging.shapes_lib import ShapePresets

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_decorators import unlock_model
from smks_core.rigging.pymonk.pymonk_exceptions import (
    JointChainTooShortError, MissingPymelLimbAttributeError)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)


IK = Ae.IK
IK_JOINTS = Ae.IK_JOINTS
IK_ANIMS = Ae.IK_ANIMS
FK = Ae.FK
SYSTEM_NODES = Ae.SYSTEM_NODES
IK_HANDLES = Ae.IK_HANDLES


class IkRigBuilder(_BaseRigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    @staticmethod
    def _get_limb_ik_joints(limb):
        assert limb, f'Expected a limb, got: {limb}.'
        limb_ik_joints = limb.ik_joints
        assert limb_ik_joints, (f'Expected ik_joint, got: {limb_ik_joints}, '
                               f'please make sure to activate the add_ik mode '
                               f'on the {limb} first.')
        return limb_ik_joints

    @staticmethod
    def _get_limb_skin_joints(limb):
        assert limb, f'Expected a limb, got: {limb}.'
        limb_skin_joints = limb.skin_joints
        assert limb_skin_joints, (f'Expected ik_joint, got: {limb_skin_joints}, '
                                f'please make sure to activate the add_ik mode '
                                f'on the {limb} first.')
        return limb_skin_joints

    @staticmethod
    def _check_attrs_dv(attr_a, attr_b):
        dv_a = pm.addAttr(attr_a, q=True, dv=True)
        dv_b = pm.addAttr(attr_b, q=True, dv=True)
        assert dv_a == dv_b, (f'Expected same dv for attr_a {attr_a} and '
                              f'attr_b {attr_b}, got: {dv_a}, {dv_b}.')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.add(Ae.IK_HANDLES)
        self._ik_attr = None

    ik_base_anim = item_limb_property(Ae.IK_BASE_ANIM, None)
    ik_pv_anim = item_limb_property(Ae.IK_PV_ANIM, None)
    ik_tip_anim = item_limb_property(Ae.IK_TIP_ANIM, None)
    ik_root_null = item_limb_property(Ae.IK_ROOT_NULL, None)
    ik_offset_null = item_limb_property(Ae.IK_OFFSET_NULL, None)

    @property
    def ik_handles(self):
        return self.get_elements(Ae.IK_HANDLES)

    @property
    def stretch_amount_attr(self):
        return self.get_attribute(Ae.STRETCH_AMOUNT)

    @property
    def pin_amount_attr(self):
        return self.get_attribute(Ae.PIN_AMOUNT)

    @property
    def length1_offset_attr(self):
        return self.get_attribute(Ae.LENGTH1_OFFSET)

    @property
    def length2_offset_attr(self):
        return self.get_attribute(Ae.LENGTH2_OFFSET)

    @property
    def ik_handle(self):
        return self.get_elements(Ae.IK_HANDLES)[0]

    ik_anim_grp = item_limb_property(Ae.IK_ANIM_GRP, None)
    ik_handle_null = item_limb_property(Ae.IK_HANDLE_NULL, None)
    fk_pv = item_limb_property(Ae.FK_PV, None)
    children_anims_anchor = item_limb_property(Ae.CHILDREN_ANIMS_ANCHOR, None)
    root_null = item_limb_property(Ae.IK_ROOT_NULL, None)
    offset_null = item_limb_property(Ae.IK_OFFSET_NULL, None)

    def _set_ik_state(self, value):
        try:
            self.ik_attr.set(value)
        except RuntimeError as e:
            LOGGER.warning(f'{str(e)}. Setting the switch_anim instead.')
            LOGGER.info(f'self.switch_anim: {self.switch_anim}')
            self.switch_anim.ik.set(value)

    def _get_best_ik_joint_parent(self):
        """
        Return the best suitable joint parent from parent_pymel_limb.
        :return:
        :rtype:
        """
        parent = self.parent
        if not parent:
            return self.global_system_grp
        parent_ik_joints = parent.ik_joints
        if parent_ik_joints:
            return parent_ik_joints[-1]
        return self._get_best_skin_joint_parent()

    def _get_parent_ik_anim_grp(self):
        """
        Recursively return the first ik_anim_grp found from self.pymel_limbs,
        up all of its ancestors.
        :return: first ik_anim_grp found in self.pymel_limbs's ancestors.
        :rtype: pm.nt.Transform
        """
        parent_ik_anim_grp = self.parent.ik_anim_grp
        return parent_ik_anim_grp if parent_ik_anim_grp else self.fly_controller

    def _create_groups(self):
        """
        Create self.ik_anim_grp and self.system_grp.
        """
        parent = self._get_parent_ik_anim_grp()

        self.ik_anim_grp = self._create_group(name='ik_anim', parent=parent)
        self.system_grp = self._create_group(name='system',
                                             parent=self.global_system_grp)
        pm.connectAttr(self.ik_attr, self.ik_anim_grp.visibility)

    def _create_kinematics_joints(self, ik=False):
        """
        Create both ik and fk joint chains base on skin_joints and also
        tip_guide's position.
        :param ik: True for creating ik joint chain, False for fk joint chain.
        :type ik: bool
        """
        if ik:
            parent = self._get_best_ik_joint_parent()
        else:
            parent = self._get_best_fk_joint_parent()

        joints = []
        for i, joint in enumerate(self.extended_skin_joints):
            matrix = pm.xform(joint, q=True, ws=True, matrix=True)
            radius = joint.radius.get()
            kwargs = {'name': str(i + 1), 'parent': parent, 'matrix': matrix,
                      'radius': radius}
            if ik:
                joint = self._create_ik_joint(**kwargs)
            else:
                parent = kwargs.get('parent')
                joint = self._create_fk_joint(**kwargs)
            pm.makeIdentity(joint, t=False, r=True, s=True, apply=True)
            parent = joint
            joints.append(joint)

    def _create_pole_vectors(self):
        self._create_fk_pv()
        self._create_ik_pv()

    def _create_fk_pv(self):
        """Create a fake pole vector bound to an fk chain."""
        joints = self.fk_joints
        pymel_limb = self.model
        aim_vector = self.aim_vector
        up_vector = self.up_vector

        if len(joints) < 3:
            raise JointChainTooShortError(f'Expected at least 3 fk_joints on '
                                          f'{pymel_limb} to create fk_pv '
                                          f'from, got: {len(joints)}.')
        base_jnt = joints[0]
        mid_jnt = joints[1]
        tip_jnt = joints[2]

        length1 = get_distance_between_items(base_jnt, mid_jnt)
        length2 = get_distance_between_items(mid_jnt, tip_jnt)

        # make a 3d scale vector from radius
        scale_factor = (mid_jnt.radius.get(), ) * 3

        mid_loc = self._create_locator('fk_middle', parent=self.system_grp)
        fk_pv = self._create_pole_vector('fk', parent=mid_loc)
        self.fk_pv = fk_pv

        pm.xform(mid_loc, ws=True,
                 matrix=pm.xform(base_jnt, q=True, ws=True, matrix=True))

        pt_const = pm.pointConstraint(base_jnt, tip_jnt, mid_loc)
        weight_aliases = pm.pointConstraint(pt_const, q=True, wal=True)
        for alias, weight in zip(weight_aliases, [abs(length2), abs(length1)]):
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

    @unlock_model
    def _connect_switch_attributes(self, ik_anim_attr):
        """
        Connect the ik attribute from switch_anim to MayaLimbModel's.
        """
        self.connect_attr(ik_anim_attr, IK, lock_source=False,
                          lock_destination=False)

    @staticmethod
    def _lock_xform_attributes(transform):
        """
        lock transform attributes
        Args:
            transform:

        Returns:

        """
        for attr in XFORM_ATTRIBUTES:
            pm.setAttr(f'{transform}.{attr}', cb=True, keyable=False)

    def _connect_switch_anim_shapes_visibility(self, switch_anim, ik_anim_attr):
        fk_anim_attr = self._get_reversed_attr(ik_anim_attr)
        for i, shape in enumerate(switch_anim.getShapes()):
            pm.connectAttr(source=ik_anim_attr if i > 2 else fk_anim_attr,
                           destination=shape.v)

    def _get_switch_transform_ref_limb(self):
        children = self.children
        if children:
            if self.type in (PymonkEnum.CLAVICLE, PymonkEnum.HIP):
                for child in children:
                    if child.type in (PymonkEnum.ARM, PymonkEnum.LEG):
                        return child
        return self.skin_joints[-1]

    def _place_switch_anim_null(self, switch_anim_null, length):
        self._offset_item_along_axis(switch_anim_null, self.up_vector, length)
        pm.xform(switch_anim_null, ws=True, ro=(0, 0, 0))

    def _create_switch_anim(self):
        """
        Create a controller that allows to switch between ik and fk at the
        base of the limb.
        """
        switch_anim = self.switch_anim
        assert not switch_anim, f'Expected no switch_anim, got: {switch_anim}'

        skin_joints = self.skin_joints
        base_skin_joint = skin_joints[0]

        # base_skin_joint_radius = base_skin_joint.radius.get()
        # scale = [base_skin_joint_radius, ] * 3

        parent = self.parent.best_fk_anim_parent

        switch_transform_ref_limb = self._get_switch_transform_ref_limb()
        guide_joints = switch_transform_ref_limb.guide_joints
        switch_offset_length = switch_transform_ref_limb.length
        assert guide_joints, (f'Expected switch_transform_ref_limb '
                              f'{switch_transform_ref_limb} of type '
                              f'{switch_transform_ref_limb.type} with '
                              f'guide_joints, got: {guide_joints}.')
        switch_transform_ref = guide_joints[-1]
        scale = [switch_transform_ref.radius.get(), ] * 3

        matrix = pm.xform(switch_transform_ref, q=True, ws=True, m=True)
        switch_anim_null = self._create_null('switch',
                                             parent=parent,
                                             matrix=matrix)
        self._switch_anim = self._create_ik_anim(
            'switch', shape_preset=ShapePresets.KINEMATICS,
            shape_direction=DEFAULT_WORLD_UP_AXIS,
            parent=switch_anim_null, matrix=matrix, scale=scale)
        switch_anim = self.switch_anim
        self._set_anim_color(switch_anim, self.switch_color)
        self.connect_single_element(
            switch_anim, Ae.SWITCH_ANIM,
            element_plug_attribute_name=Ae.LIMB_PART_LABEL)

        self._place_switch_anim_null(switch_anim_null, switch_offset_length)

        self._lock_xform_attributes(switch_anim)
        ik_anim_attr = self._add_model_attribute(switch_anim, IK)
        self._connect_switch_anim_shapes_visibility(switch_anim, ik_anim_attr)
        self._connect_switch_attributes(ik_anim_attr)
        return switch_anim

    def _connect_switch_attribute_to_root_switch_anim(self):
        """
        Add a new attribute to the root's self.display_anim controller and
        connect it into the self.switch_anim.ik attribute
        """
        # add_attr(self.display_anim, 'separator', ln=f'{self.label}_ik_ctrl')
        add_separator(self.display_anim, f'{self.label}_ik_ctrl')
        # remote_ik_attr = add_attr(self.display_anim, 'double', ln=IK,
        #                           min_value=0, max_value=1)
        remote_ik_attr = self._add_model_attribute(self.display_anim, IK)
        switch_anim_ik_attr = pm.PyNode(f'{self.switch_anim}.{IK}')
        switch_anim_ik_attr.set(lock=False)
        pm.connectAttr(remote_ik_attr, switch_anim_ik_attr)
        switch_anim_ik_attr.set(lock=True)

    def _create_ik_base_anim(self):
        """
        Create an anim controller that allows to offset the ik chain's root
        joint position.
        """
        parent_limb = self.parent
        root_ik_jnt = self.ik_joints[0]
        parent_node = parent_limb.best_fk_anim_parent
        matrix = pm.xform(root_ik_jnt, q=True, ws=True, matrix=True)
        null = self._create_null('ik_anim', parent=parent_node, matrix=matrix)
        scale = (root_ik_jnt.radius.get(),) * 3
        self.ik_base_anim = self._create_ik_anim(
            'ik', shape_preset=ShapePresets.SQUARE, parent=null,
            scale=scale, matrix=matrix)
        pm.pointConstraint(self.ik_base_anim, root_ik_jnt)

    def _create_ik_tip_anim(self):
        """
        Create a controller for last ik_joint and parent all the limbs's ik
        handles to it.
        """
        joint = self.ik_joints[-1]
        radius = joint.radius.get()
        matrix = pm.xform(joint, q=True, ws=True, matrix=True)
        ik_tip_anim_null = self._create_null('ik_tip',
                                             parent=self.fly_controller,
                                             matrix=matrix)
        self.ik_tip_anim = self._create_ik_anim(
            'ik', shape_preset=ShapePresets.SQUARE, parent=ik_tip_anim_null,
            scale=[radius, ] * 3, matrix=matrix)
        pm.parentConstraint(self.ik_tip_anim, joint)

    def _rig_fk_attr(self):
        """
        Connect the MayaLimbModel's "fk" attribute that reverses the ik
        attribute
        """
        reversed_ik_attr = self._get_reversed_attr(self.ik_attr)
        self.connect_attr(reversed_ik_attr, FK)
        self.ik_attr.set(0)

    def _get_solver_type(self):
        ik_joints_amount = len(self.ik_joints)
        if ik_joints_amount == 2:
            return 'ikSCsolver'
        elif ik_joints_amount == 3:
            return 'ikRPsolver'
        elif ik_joints_amount > 3:
            mel.eval('ikSpringSolver;')
            return 'ikSpringSolver'
        else:
            raise TypeError('Unable to define a proper type of Solver based '
                            f'on {ik_joints_amount} self.ik_joints.')

    def _create_ik_handle(self):
        """
        Create an ik_handle_null and an ikHandle parented under it, on
        self.ik_joints. Child limb builder can then use this ik_handle_null
        example: hand anim controller controlling arm ik handle.
        """
        # create the IK

        start_joint = self.ik_joints[0]
        end_joint = self.ik_joints[-1]
        matrix = pm.xform(end_joint, q=True, ws=True, matrix=True)
        ik_handle_null = self._create_null('ikHandle', matrix=matrix)

        name = self._get_name('ikHandle')
        solver = self._get_solver_type()
        ik_handle, effector = pm.ikHandle(sj=start_joint, ee=end_joint,
                                          solver=solver, n=name)
        pm.hide(ik_handle)
        self.connect_multi_element(ik_handle, IK_HANDLES)

        pm.parent(ik_handle, ik_handle_null)
        self.ik_handle_null = ik_handle_null

    def _create_ik_pv(self):
        """
        Create an ik pole vector controller base on FK PoleVector (self.fk_pv).
        """
        # matrix = pm.xform(self.fk_pv, q=True, ws=True, matrix=True)
        fk_pv_position = pm.xform(self.fk_pv, q=True, ws=True, t=True)
        matrix = get_matrix_from_position(fk_pv_position)
        radius = self.ik_joints[1].radius.get()
        pv_null = self._create_null(name='pv', matrix=matrix,
                                    parent=self.ik_anim_grp)
        self.ik_pv_anim = self._create_ik_anim(
            name='pv', matrix=matrix, parent=pv_null, scale=[radius, ] * 3,
            shape_preset=ShapePresets.AXES)
        pm.poleVectorConstraint(self.ik_pv_anim, self.ik_handles[0])

    def _create_ik_handle_anim(self):
        """
        Create a controller to drive the ikHandle. DEPRECATED
        """
        matrix = pm.xform(self.ik_handle, q=True, ws=True, matrix=True)
        ik_anim_null = self._create_null(name=Ae.IK, matrix=matrix,
                                         parent=self.ik_anim_grp)
        self.ik_tip_anim = self._create_ik_anim(
            name=Ae.IK, matrix=matrix, parent=ik_anim_null,
            shape_preset=ShapePresets.SQUARE)
        ik_tip_anim = self.ik_tip_anim
        pm.pointConstraint(ik_tip_anim, self.ik_handle)

    def _ik_fk_blend(self, ik_jnt, fk_jnt, skin_jnt, i):
        """
        Create a blendColor node to help switch between two source transforms to
        drive a third item's transforms.
        """
        for attr in 'trs':
            blend = self._create_node(NodeTypes.BLEND_COLORS,
                                      extra_part=f'{i}_{attr}_ik_fk')
            pm.connectAttr(f'{ik_jnt}.{attr}', blend.color1)
            pm.connectAttr(f'{fk_jnt}.{attr}', blend.color2)
            pm.connectAttr(blend.output, f'{skin_jnt}.{attr}', force=True)
            pm.connectAttr(self.ik_attr, blend.blender)

    def _blend_joint_chains(self):
        """
        Run the _ik_fk_blend method on each joints along ik, fk and
        extended_skin_joints chains.
        """
        for i, (ik, fk, skin) in enumerate(zip(self.ik_joints, self.fk_joints,
                                               self.extended_skin_joints)):
            self._ik_fk_blend(ik, fk, skin, i)

    def _rig_visibility(self):
        """
        Connect the ik and fk attributes to the corresponding controllers shapes
        visibility attribute.
        """
        for ik_anim in self.ik_anims:
            try:
                if ik_anim == self.switch_anim:
                    continue
            except MissingPymelLimbAttributeError as e:
                LOGGER.warning(str(e))
            self.connect_attr(Ae.IK, ik_anim.getShape().visibility)

        for fk_anim in self.fk_anims:
            self.connect_attr(Ae.FK, fk_anim.getShape().visibility,
                              lock_source=True)

    def _create_children_anims_anchor(self):
        """
        Create a null that follows the last skin joint, so that controllers
        can parent to it and follow the limbs, whether it's in Ik or Fk mode.
        Better to use on limbs without ik-fk switch, but with ik-fk parent.
        """
        tip_joint = self.skin_joints[-1]
        try:
            if self.tip_joint:
                tip_joint = self.tip_joint
        except MissingPymelLimbAttributeError as e:
            LOGGER.warn(str(e))
        matrix = pm.xform(tip_joint, q=True, ws=True, matrix=True)
        self.children_anims_anchor = self._create_null(
            Ae.CHILDREN_ANIMS_ANCHOR,
            parent=self.fly_controller,
            matrix=matrix)
        pm.parentConstraint(tip_joint, self.children_anims_anchor)
        pm.connectAttr(tip_joint.s, self.children_anims_anchor.s)

    @unlock_model
    def _connect_follower_ik_attr(self, follower):
        follower_ik_attribute = follower.get_attribute(IK)
        if self.ik_attr not in pm.listConnections(follower_ik_attribute,
                                                  p=True):
            follower.connect_attr(IK, self.ik_attr)
        else:
            LOGGER.debug(f'Ik connection of {follower_ik_attribute} ->'
                         f' {self.ik_attr} already made.')

    def _create_reverse_ik_tip_anim(self):
        """
        Create a controller for last ik_joint and parent all the limbs's ik
        handles to it.
        """
        joint = self.ik_joints[-1]
        radius = joint.radius.get()
        matrix = pm.xform(joint, q=True, ws=True, matrix=True)
        base_name = 'reverse_ik'
        self.ik_root_null = self._create_null(f'{base_name}_root_anim',
                                              parent=self.global_anim_grp,
                                              matrix=matrix)
        offset_null = self._create_null(f'{base_name}_anim_offset',
                                        parent=self.ik_root_null, matrix=matrix)
        self.ik_offset_null = offset_null

        self.foot_reverse_ik_anim = self._create_ik_anim(
            base_name, shape_preset=ShapePresets.SQUARE,
            parent=self.ik_offset_null, matrix=matrix, scale=[radius, ] * 3)

    def _parent_followers_ik_handles(self):
        """
        Look through all follower limbs and parent their ik handle (if they
        have any) to the first controller.
        """
        for follower in self.followers:
            try:
                ik_handles = follower.ik_handle_null
            except Exception as e:
                LOGGER.warning(str(e))
                ik_handles = follower.ik_handles
            if ik_handles:
                pm.select(cl=True)
                pm.parent(ik_handles, self.ik_anims[-1])
            self._connect_follower_ik_attr(follower)

    @staticmethod
    def _get_extra_part(name_suffix, i):
        if i == -1:
            return f'total_{name_suffix}'
        else:
            return f'{name_suffix}{i}'

    def _get_length_attr(self, start_transform, end_transform, i):
        """
        Create a distance between node from start_transform to end_transform
        and return the new distance attribute.
        :param start_transform: transform to start getting distance from.
        :type start_transform: pm.nt.Transform
        :param end_transform: transform to end getting distance from.
        :type end_transform: pm.nt.Transform
        :param i: increment suffix
        :type i: int
        :return: distance attribute that dynamically expresses the distance
        between start_transform and end_transform.
        :rtype: pm.Attribute
        """
        distance_node = self._create_node('distanceBetween',
                                          extra_part=self._get_extra_part(
                                              'length', i))
        pm.connectAttr(start_transform.worldMatrix[0], distance_node.inMatrix1)
        pm.connectAttr(end_transform.worldMatrix[0], distance_node.inMatrix2)
        return distance_node.distance

    def _get_default_scalable_length_attr(self, start_item, end_item, i):
        """
        Multiply given length attr by a global scale attribute and return the
        output attribute
        :param start_item: start item transform to calculate distance from.
        :type start_item: pm.nt.Transform
        :param end_item: end item transform to calculate distance from.
        :type end_item: pm.nt.Transform
        :param i: segment number
        :type i: int
        :return: scalable default length attribute
        :rtype: pm.Attribute
        """
        length_extra_part = self._get_extra_part('length', i)
        mult = self._create_node('multDoubleLinear',
                                 extra_part=f'global_scale_{length_extra_part}')
        length_value = get_distance_between_items(start_item, end_item)
        mult.input1.set(length_value)
        pm.connectAttr(self.global_scale_attr, mult.input2)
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
        stretch_extra_part = self._get_extra_part('stretch_ratio', i)
        md = self._create_node(NodeTypes.MULTIPLY_DIVIDE,
                               extra_part=stretch_extra_part)
        md.operation.set(2)  # set to divide mode
        pm.connectAttr(length_attr, md.input1X)
        pm.connectAttr(default_length_attr, md.input2X)
        return md.outputX

    def _get_flex_stretch_attr(self, stretch_ratio_attr):
        """
        Get a conditional stretch_ratio that never goes below 1 (flex mode).
        :param stretch_ratio_attr: stretch ration attribute (1 for no stretch)
        :type stretch_ratio_attr: pm.Attribute
        :return: conditional stretch value (1 in flex mode, stretch_ratio in
        stretch_mode)
        :rtype: pm.Attribute
        """
        cnd = self._create_node(NodeTypes.CONDITION, extra_part='flex_stretch')
        pm.connectAttr(stretch_ratio_attr, cnd.firstTerm)
        cnd.secondTerm.set(1.0)
        cnd.operation.set(3)
        pm.connectAttr(stretch_ratio_attr, cnd.colorIfTrueR)
        cnd.colorIfFalseR.set(1.0)
        return cnd.outColorR

    def _get_blended_flex_stretch_attr(self, flex_stretch_attr):
        """
        Return a blended attribute with two extreme values:
        - flex_stretch_attr for stretch_amount_attr = 1
        - 1 for stretch_amount_attr = 0
        :param flex_stretch_attr: flex stretch attribute
        :type flex_stretch_attr: pm.Attribute
        :return: blended attribute
        :rtype: pm.Attribute
        """
        blend = self._create_node(NodeTypes.BLEND_COLORS,
                                  extra_part='flex_stretch')
        self.connect_attr(self.stretch_amount_attr, blend.blender)
        pm.connectAttr(flex_stretch_attr, blend.color1R)
        blend.color2R.set(1.0)
        return blend.outputR

    def _get_blended_pin_attrs(self, pin_ratio_attrs,
                               blended_flex_stretch_attr):
        """
        Return a blended attribute with two extreme values:
        - pin_ratio_attrs for pin_amount_attr = 1
        - blended_flex_stretch_attr for pin_amount_attr = 0
        :param pin_ratio_attrs: pin_ratio attributes for first and second
        joints.
        :type pin_ratio_attrs: (pm.Attribute, pm.Attribute)
        :param blended_flex_stretch_attr: blended_flex_stretch attribute.
        :type blended_flex_stretch_attr: pm.Attribute
        :return: blended pin attributes
        :rtype: (pm.Attribute, pm.Attribute)
        """
        blend = self._create_node(NodeTypes.BLEND_COLORS, extra_part='pin')
        pm.connectAttr(self.pin_amount_attr, blend.blender)
        pm.connectAttr(pin_ratio_attrs[0], blend.color1R)
        pm.connectAttr(pin_ratio_attrs[1], blend.color1G)
        pm.connectAttr(blended_flex_stretch_attr, blend.color2R)
        pm.connectAttr(blended_flex_stretch_attr, blend.color2G)
        return blend.outputR, blend.outputG

    def _get_length_offset_add_attr(self, length_offset_attr, i):
        """
        Get an add attribute
        :param i: segment index. Can either be 1 or 2.
        :type i: int
        :return: input1 + 1
        :rtype: pm.Attribute
        :raises:
            IndexError: if if is not in (1, 2)
        """
        if i not in (1, 2):
            raise IndexError(f'Expected either 1 or 2, got {i}.')
        add = self._create_node(NodeTypes.ADD_DOUBLE_LINEAR,
                                extra_part=f'length{i}_offset')
        pm.connectAttr(length_offset_attr, add.input1)
        add.input2.set(1.0)
        return add.output

    def _get_length_offset_mult_attr(self, blended_pin_attr, length_offset_attr,
                                     i):
        """
        Return a multiplied attribute of blended_pin_attr with
        length_offset_attr.
        :param blended_pin_attr: blended pin attribute.
        :type blended_pin_attr: pm.Attribute
        :param length_offset_attr: length offset attribute.
        :type length_offset_attr: pm.Attribute
        :param i: segment index.
        :type i: int
        :return: blended_pin_attr * length_offset_attr.
        :rtype: pm.Attribute
        """
        mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
                                extra_part=f'length{i}_offset')
        pm.connectAttr(blended_pin_attr, mdl.input1)
        pm.connectAttr(length_offset_attr, mdl.input2)
        return mdl.output

    def _get_joint_stretch_input_attr(self, joint):
        """
        Return the appropriate scale axis attribute for stretching connection,
        based on self.aim_vector.
        :param joint: joint that should receive scale stretching.
        :type joint: pm.nt.Joint
        :return: appropriate scale axis stretch attribute.
        :rtype: pm.Attribute
        """
        axis = get_axis_from_vector([abs(_) for _ in self.aim_vector])
        return pm.Attribute(f'{joint}.s{axis}')

    def _connect_ik_joint_scale(self, length_offset_mult_attr, joint):
        joint_stretch_input_attr = self._get_joint_stretch_input_attr(joint)
        pm.connectAttr(length_offset_mult_attr, joint_stretch_input_attr)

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
        axis_name = get_axis_from_vector([abs(_) for _ in self.aim_vector])
        stretch_attr = pm.PyNode(f'{joint}.s{axis_name}')
        pm.connectAttr(stretch_ratio_attr, stretch_attr)
        axes_left = list(AXES)
        axes_left.pop(axes_left.index(axis_name))
        for mass_conservation_axis in axes_left:
            conservation_attr = pm.PyNode(f'{joint}.s{mass_conservation_axis}')
            pm.connectAttr(mass_conservation_attr, conservation_attr)

    def _get_mass_conservation_attr(self, stretch_ratio_attr, i):
        """
        Create node to calculate the mass_conservation value from given
        stretch_ratio_attr and return its resulting value attribute, such as
        f(x) = 1/√x
        :param stretch_ratio_attr:
        :type stretch_ratio_attr:
        :param i: index (-1 for total)
        :type i: int
        :return: mass conservation attribute that compensate the volume lost
        proportionally to given stretch attr's value.
        :rtype: pm.Attribute
        """
        # get sqrt
        sqrt_extra_part = self._get_extra_part('sqrt', i)
        sqrt_md = self._create_node(NodeTypes.MULTIPLY_DIVIDE,
                                    extra_part=sqrt_extra_part)
        sqrt_md.operation.set(3)  # set to power
        pm.connectAttr(stretch_ratio_attr, sqrt_md.input1X)
        sqrt_md.input2X.set(0.5)  # pow 0.5 for square root

        # get inverse
        inv_extra_part = self._get_extra_part('inv', i)
        inv_md = self._create_node(NodeTypes.MULTIPLY_DIVIDE,
                                   extra_part=inv_extra_part)
        inv_md.operation.set(2)  # set to divide
        inv_md.input1X.set(1)  # 1/x for inverse
        pm.connectAttr(sqrt_md.outputX, inv_md.input2X)

        mass_conservation_attr = inv_md.outputX
        return mass_conservation_attr

    def _get_total_length_attr(self, length_attr1, length_attr2):
        """
        Create an addDoubleLinear node to add given length_attr1 and
        length_attr2.
        :param length_attr1: first length attribute to add
        :type length_attr1: pm.Attribute
        :param length_attr2: second length attribute to add
        :type length_attr2: pm.Attribute
        :return: sum attribute of length_attr1 + length_attr2
        :rtype: pm.Attribute
        """
        adl = self._create_node(NodeTypes.ADD_DOUBLE_LINEAR,
                                extra_part='total_length')
        pm.connectAttr(length_attr1, adl.input1)
        pm.connectAttr(length_attr2, adl.input2)
        return adl.output

    def _get_default_length_attr(self, length):
        """
        Create an addDoubleLinear node to add given length_attr1 and
        length_attr2.
        :param length: limb's length value
        :type length: float
        :return: sum attribute of length_attr1 + length_attr2
        :rtype: pm.Attribute
        """
        assert length and type(length) is float, ('Expected a strictly '
                                                  'positive float length, '
                                                  f'got: {length}.')
        adl = self._create_node(NodeTypes.ADD_DOUBLE_LINEAR,
                                extra_part='total_length')
        adl.input1.set(length)
        adl.input2.set(1.0)
        return adl.output

    def _connect_ik_pv_attributes(self):
        pin_anim_attr = self._add_model_attribute(self.ik_pv_anim,
                                                  Ae.PIN_AMOUNT)
        pm.connectAttr(pin_anim_attr, self.pin_amount_attr)

    def _connect_mass_comp_attribute(self):
        self._initialize_attribute(Ae.MASS_COMP_AMOUNT)
        mass_comp_anim_attr = self._add_model_attribute(self.switch_anim,
                                                        Ae.MASS_COMP_AMOUNT)
        pm.connectAttr(mass_comp_anim_attr, self.mass_comp_amount_attr)

    def _add_stretch_and_squash(self):
        """
        Add stretch feature on the ik limbs.
        """
        ik_joints = self.ik_joints
        ik_handles_amount = len(self.ik_handles)
        if ik_handles_amount > 1:
            raise IndexError(f'Expected a single ikHandle, got: '
                             f'{ik_handles_amount}.')
        ik_handle = self.ik_handles[0]
        ik_handle_null = self.ik_handle_null
        ik_root_position_transform = self.ik_base_anim
        chain_length = len(ik_joints)
        ik_pv_anim = self.ik_pv_anim
        if len(ik_joints) > 3:
            raise IndexError(f'Expected a 3 joints chain, got {chain_length}.')

        # Create MayaLimbModel control attributes
        settings = (Ae.STRETCH_AMOUNT, Ae.PIN_AMOUNT, Ae.LENGTH1_OFFSET,
                    Ae.LENGTH2_OFFSET)
        for attr_model in settings:
            try:
                self.add_attribute(attr_model)
            except AttributeNameError as e:
                LOGGER.debug(str(e))

        # get length1 and length2 global scale multDoubleLinear (default
        # length * global
        # scale)
        if len(ik_joints) == 3:
            default_length_attr1 = self._get_default_scalable_length_attr(
                ik_joints[0], ik_joints[1], i=1)
            default_length_attr2 = self._get_default_scalable_length_attr(
                ik_joints[1], ik_joints[2], i=2)
            # get total_rest_length addDoubleLinear node to add both lengths
            total_length_attr = self._get_total_length_attr(
                default_length_attr1,
                default_length_attr2)

            # get pin lengths (lengths to match for full pin)
            pin1_length_attr = self._get_length_attr(ik_root_position_transform,
                                                     ik_pv_anim, 1)
            pin2_length_attr = self._get_length_attr(ik_pv_anim, ik_handle_null,
                                                     2)

            pin1_ratio_attr = self._get_stretch_ratio_attr(pin1_length_attr,
                                                           default_length_attr1,
                                                           1)
            pin2_ratio_attr = self._get_stretch_ratio_attr(pin2_length_attr,
                                                           default_length_attr2,
                                                           2)
        else:
            total_length_attr = self._get_default_length_attr(self.length)
            pin1_ratio_attr = None
            pin2_ratio_attr = None

        # get stretch length (length to match for full stretch)
        stretch_length_attr = self._get_length_attr(ik_root_position_transform,
                                                    ik_handle_null, -1)

        stretch_ratio_attr = self._get_stretch_ratio_attr(
            stretch_length_attr, total_length_attr, -1)

        # get a conditional stretch_ratio that never goes below 1 (flex mode).
        flex_stretch_attr = self._get_flex_stretch_attr(stretch_ratio_attr)

        blended_flex_stretch_attr = self._get_blended_flex_stretch_attr(
            flex_stretch_attr)

        if pin1_ratio_attr and pin2_ratio_attr:
            blended_pin1_attr, blended_pin2_attr = self._get_blended_pin_attrs(
                (pin1_ratio_attr, pin2_ratio_attr),
                blended_flex_stretch_attr)
            length1_offset_attr = self._get_length_offset_add_attr(
                self.length1_offset_attr, 1)
            length2_offset_attr = self._get_length_offset_add_attr(
                self.length2_offset_attr, 2)
            length1_offset_mult_attr = self._get_length_offset_mult_attr(
                blended_pin1_attr, length1_offset_attr, 1)
            length2_offset_mult_attr = self._get_length_offset_mult_attr(
                blended_pin2_attr, length2_offset_attr, 2)

            self._connect_ik_joint_scale(length1_offset_mult_attr, ik_joints[0])
            self._connect_ik_joint_scale(length2_offset_mult_attr, ik_joints[1])

        if self.ik_pv_anim:
            self._connect_ik_pv_attributes()
        self._connect_mass_comp_attribute()

    def _connect_stretch_attributes(self):
        """
        Get the list of stretch control attributes from AttributesEnum,
        and for each follower of self.pymel_limbs, duplicate those attributes
        from follower to self.ik_anim and then connects them backward,
        from self.ik_anim.attr to follower.attr.
        """
        ind = Indent(0)
        ik_base_anim = self.ik_base_anim
        ik_pv_anim = self.ik_pv_anim
        switch_anim = self.switch_anim
        ik_anims = [ik_base_anim, ]
        if ik_pv_anim:
            ik_anims.append(ik_pv_anim)
        if switch_anim:
            ik_anims.append(switch_anim)
        for i, follower in enumerate(self.followers):
            for ik_anim in ik_anims:
                add_attr(ik_anim, 'separator', follower.type)
            for attr_name in Ae.STRETCH_ATTRIBUTES:
                pymel_limb_attr = follower.get_attribute(attr_name)
                # if attr_name == Ae.PIN_AMOUNT and ik_pv_anim:
                #     ik_anim = ik_pv_anim
                # elif attr_name == Ae.STRETCH_AMOUNT and switch_anim:
                #     ik_anim = self.switch_anim
                # else:
                #     ik_anim = ik_base_anim
                ik_anim = ik_base_anim
                if ik_anim is None:
                    raise ValueError('ik_anim cannot be None.')
                assert pm.objExists(ik_anim), (f'Expecting an existing '
                                               f'ik_anim, got: {ik_anim}.')
                try:
                    attr = duplicate_attribute(pymel_limb_attr, ik_anim)
                except AttributeNameError as e:
                    attr = pm.PyNode(f'{ik_anim}.{attr_name}')
                follower.connect_attr(attr, attr_name)

    def get_leader_ik_attr_recursive(self, return_limb=False):
        """
        Recursively seek, bottom up, and return the top ik chain leader limbs or
        ik attribute which is identified as the first PymelLimb with a True,
        add_ik attribute value, and a parent with a False add_ik attribute
        value.
        :param return_limb: set to True if you want to return the pymel_limbs
        itself.
        :type return_limb: bool
        :return: leader_ik_attr or leader_ik PymelLimb
        :rtype: pm.nt.Transform, PymelLimb
        """
        parent = self.parent
        if not parent.add_ik and self.add_ik:
            return self if return_limb else self.add_ik_attr
        else:
            return parent.get_leader_ik_attr_recursive(return_limb=return_limb)
        # return parent.get_switch_anim_recursive(return_limb=return_limb)

    def _lock_attribute(self, destination_attr):
        """
        Lock either a given full attribute (node name . attribute name) or an
        attribute from the limb model (by default if only an attribute name
        is provided)
        :param destination_attr: full attribute or only attribute name (str)
        :return: None
        """
        try:
            destination_attr = pm.PyNode(destination_attr)
        except pm.MayaNodeError:
            destination_attr = self.get_attribute(destination_attr)
        destination_attr.set(lock=True)

    def _connect_ik_state(self, lock_destination=True):
        """
        Identify the ik_leader_limb (first parent limbs with a switch anim), and
        connects ik state from it.
        """
        model = self.model
        leader_ik_limb = self.get_leader_ik_attr_recursive(return_limb=True)
        if leader_ik_limb == model:
            raise RuntimeError('ik_leader_limb should always be different from '
                               f'model: {model}.')
        try:
            self.connect_attr(leader_ik_limb.ik_attr, Ae.IK,
                              lock_destination=lock_destination)
        except RuntimeError as e:
            LOGGER.warning(str(e))
            if lock_destination:
                self._lock_attribute(Ae.IK)

        try:
            self.connect_attr(leader_ik_limb.fk_attr, Ae.FK)
        except RuntimeError as e:
            LOGGER.warning(str(e))

    def _create_ik_offset_anim(self, scale, matrix):
        self.ik_offset_anim = self._create_ik_anim(
            'ik_offset', shape_preset=ShapePresets.FOCUS,
            parent=self.ik_base_anim, scale=scale, matrix=matrix)
        offset_visibility_attr = add_attr(self.ik_base_anim, 'bool',
                                          ln='offset_visibility', dv=False)
        self._connect_attr(offset_visibility_attr, self.ik_offset_anim.v)
        return self.ik_offset_anim

    def _get_constraint_weight_attr(self, attr_holder, ln):
        attr_model = DoubleAttr(f'{ln}_auto_orient', min_value=0,
                                max_value=1, dv=0, keyable=True)
        blend_attr = self._add_model_attribute(attr_holder, attr_model)
        return blend_attr

    def _constrain_parent_last_bend_extreme_anim_null(self):
        """
        Constrain last bend extreme anim null with first hand skin joint.
        """
        # pm.connectAttr(self.skin_joints[0].ry,
        #                self.parent.bend_extreme_anim_nulls[-1].ry)
        pm.parentConstraint(self.skin_joints[0],
                            self.parent.bend_extreme_anim_nulls[-1], mo=True)


    def build(self):
        """
        create the whole rig of this limb
        :return:
        :rtype:
        """
        self._pre_build()
        self._init_attributes()
        self._init_global_rig_groups()
        self._create_groups()
        self._create_tip_joint()
        for ik in (False, True):
            self._create_kinematics_joints(ik=ik)

        self._rig_fk_attr()
        ik_switch_mode = 1

        if ik_switch_mode == 1:
            if not self.switch_anim:
                self._create_switch_anim()
        elif ik_switch_mode == 2:
            # Poor code design? (breaks modularity) -> try to have all visibility
            # controls on each PymelLimb?
            self._connect_switch_attribute_to_root_switch_anim()

        assert self.fk_attr.get() == 1, (f'Expected fk is reversed ik, '
                                         f'got ik = {self.ik_attr}, '
                                         f'fk = {self.fk_attr}.')

        self._create_ik_base_anim()
        self._create_ik_handle()

        try:
            self._create_pole_vectors()
        except JointChainTooShortError as e:
            LOGGER.debug(str(e))

        self._blend_joint_chains()
        self._rig_visibility()
        self._connect_ik_state()
        self._add_stretch_and_squash()

        self._create_or_update_limb_anim_set(
            anim_type_attributes=(Ae.IK_ANIMS,))
        self._post_build()
