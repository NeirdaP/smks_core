from typing import List, Tuple, Union

from maya import mel, cmds
import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, Joint

from smks_core.src.logging import LOGGER

from smks_core.src.exceptions import AttributeNameError
from smks_core.src.maya.bounding_boxes import get_items_bounding_box
from smks_core.src.maya.nodes.attributes.add import add_attr, add_separator
from smks_core.src.maya.nodes.attributes.connections import connect_attributes
from smks_core.src.maya.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.src.maya.nodes.attributes.enums import (ExtendedAttributeType,
                                                       MayaAttributeType)
from smks_core.src.maya.rigging.constants import DEFAULT_WORLD_UP_AXIS

from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.rig_builder import RigBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import \
    get_switch_anim_recursive

from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_limb_model)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_parent_limb

from smks_core.src.python.maths.vectors.utils import get_axis_from_vector
from smks_core.src.python.maths.constants import AXES
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.pymel import (get_distance_between_items)
from smks_core.src.maya.nodes.xforms.cmds import (get_world_position,
                                                  get_world_matrix)

from smks_core.src.maya.rigging.smart_create import get_matrix_from_position
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset

from smks_core.src.pymonk.core.exceptions.builders import (JointChainTooShortError,
                                                           MissingAnimError)
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.maya.limb_attributes import LimbAttribute


class IkRigBuilder(RigBuilder):
    """
    Rig builder that creates ik rigging system with Ik-Fk switch.
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.IK_HANDLES,
                                      LimbAttribute.IK_PV_ANIM})
        self._ik_attr = None

    # region Properties
    @property
    def ik_attr(self):
        return self.limb.ik_attr

    @property
    def fk_attr(self):
        return self.limb.fk_attr

    @property
    def switch_anim(self):
        return get_switch_anim_recursive(self.limb)

    @property
    def ik_offset_null(self):
        return self.limb.ik_offset_null

    @property
    def ik_handle_null(self):
        return self.limb.ik_handle_null

    @property
    def ik_root_null(self):
        return self.limb.ik_root_null
    # endregion

    # region Static Methods
    @staticmethod
    def _connect_follower_stretch_attribute(
            follower: MayaLimb, ik_anims: List[Transform]):
        for ik_anim in ik_anims:
            add_attr(ik_anim, ExtendedAttributeType.SEPARATOR,
                     follower.build_type)
        for attr_name in LimbAttribute.STRETCH_ATTRIBUTES:
            pymel_limb_attr = follower.attribute.get(attr_name)

            ik_base_anim = ik_anims[0]
            if ik_base_anim is None:
                raise ValueError('ik_anim cannot be None.')
            assert pm.objExists(ik_base_anim), (f'Expecting an existing '
                                                f'ik_anim, got: {ik_base_anim}.')
            try:
                LOGGER.info(f'pymel_limb_attr: {pymel_limb_attr}')
                attr = duplicate_attribute(pymel_limb_attr, ik_base_anim)
            except AttributeNameError as e:
                attr = pm.PyNode(f'{ik_base_anim}.{attr_name}')
            follower.elements.connect.connect_attr(attr, attr_name)

    @staticmethod
    def _adjust_cube_ik_anim_shape(foot_ik_anim, guide_transforms):
        if not foot_ik_anim:
            raise MissingAnimError(f'Expected a foot_ik_anim, got: '
                                   f'{foot_ik_anim}')
        guide_transforms.append(foot_ik_anim)
        bbox = [-1, -1, -1, 1, 1, 1]
        bbox = get_items_bounding_box(guide_transforms, include_shapes=False)
        minx, miny, minz, maxx, maxy, maxz = bbox
        coordinates = (
        ((5, 9), (minx, miny, maxz)), ((6, 14), (minx, miny, minz)),
        ((3, 15), (minx, maxy, minz)), ((0, 4), (minx, maxy, maxz)),

        ((8, 10), (maxx, miny, maxz)), ((7, 13), (maxx, miny, minz)),
        ((2, 12), (maxx, maxy, minz)), ((1, 11), (maxx, maxy, maxz)))
        for indexes, position in coordinates:
            vertices = [f'{foot_ik_anim}.cv[{i}]' for i in indexes]
            pm.xform(vertices, ws=True, t=position)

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

    # endregion

    # region Class Methods
    @classmethod
    def get_leader_ik_attr_recursive(
            cls, limb: MayaLimb, return_limb: bool = None) -> Union[
        Attribute, MayaLimb]:
        """
        Recursively seek, bottom up, and return the top ik chain leader limbs
        or ik attribute which is identified as the first PymelLimb with a True,
        add_ik attribute value, and a parent with a False add_ik attribute
        value.
        Args:
            limb: limb to look from.
            return_limb: set to True if you want to return the MayaLimb itself.

        Returns:
            leader ik attribute, or MayaLimb holding the leader ik attribute.
        """
        parent = get_parent_limb(limb)
        if not parent.add_ik and limb.add_ik:
            return limb if return_limb else limb.add_ik_attr
        else:
            return cls.get_leader_ik_attr_recursive(parent,
                                                    return_limb=return_limb)
    # endregion

    # region Public Method
    @log_build
    def build(self):
        """
        create the whole rig of this limb
        """
        # self._pre_build()
        self._init_attributes()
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
            # Poor code design? (breaks modularity)
            # -> try to have all visibility controls on each PymelLimb?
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

        self._create_or_update_limb_anim_set(anim_type_attributes=(
        LimbAttribute.IK_ANIMS,))  # self._post_build()
    # endregion

    # region Private Methods
    def _set_ik_state(self, value: float):
        """
        Try to set limb's ik attribute to the given value. If any exception
        occurs, set the switch_anim's ik attribute instead.
        Args:
            value: usually either 0, for fk mode, or 1 for ik mode.
        """
        try:
            ik_attr = self.limb.ik_attr
            ik_attr.set(value)
            cmds.addAttr(ik_attr.name(), e=True, dv=value)
        except RuntimeError as e:
            LOGGER.warning(f'{str(e)}. Setting the switch_anim instead.')
            switch_anim = self.switch_anim
            switch_anim.ik.set(value)
            cmds.addAttr(switch_anim.ik.name(), e=True, dv=value)

    def _get_best_ik_joint_parent(self) -> Transform:
        """

        Returns:
            best suitable joint parent from parent_pymel_limb.
        """
        parent = self.parent
        if not parent:
            return self.root.system_grp
        parent_ik_joints = parent.ik_joints
        if parent_ik_joints:
            return parent_ik_joints[-1]
        return self._get_best_skin_joint_parent()

    def _get_parent_ik_anim_grp(self) -> Transform:
        """
        Recursively return the first ik_anim_grp found from self.pymel_limbs,
        up all of its ancestors.
        :return: first ik_anim_grp found in self.pymel_limbs's ancestors.
        :rtype: pm.nt.Transform
        """
        parent_ik_anim_grp = self.parent.ik_anim_grp
        if parent_ik_anim_grp:
            return parent_ik_anim_grp
        else:
            return self.root.fk_anims[-1]

    def _create_groups(self):
        """
        Create self.ik_anim_grp and self.limb_system_grp.
        """
        self._initialize_limb_system_grp()

        parent = self._get_parent_ik_anim_grp()
        self.ik_anim_grp = self._create_group(extra_part='ik_anim',
                                              parent=parent)

        pm.connectAttr(self.limb.ik_attr, self.ik_anim_grp.visibility)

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
        for i, joint in enumerate(self.limb.extended_skin_joints):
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
        joints = self.limb.fk_joints
        limb_model = self.limb.model
        aim_vector = self.limb.aim_vector
        up_vector = self.limb.up_vector

        if len(joints) < 3:
            raise JointChainTooShortError(f'Expected at least 3 fk_joints on '
                                          f'{limb_model} to create fk_pv '
                                          f'from, got: {len(joints)}.')
        base_jnt = joints[0]
        mid_jnt = joints[1]
        tip_jnt = joints[2]

        length1 = get_distance_between_items(base_jnt, mid_jnt)
        length2 = get_distance_between_items(mid_jnt, tip_jnt)

        # make a 3d scale vector from radius
        scale_factor = (mid_jnt.radius.get(), ) * 3

        mid_loc = self._create_locator(extra_part='fk_middle',
                                       parent=self.limb_system_grp)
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

    @unlock_limb_model
    def _connect_switch_attributes(self, ik_anim_attr):
        """
        Connect the ik attribute from switch_anim to MayaLimbModel's.
        """
        self.connect_attr(ik_anim_attr, LimbAttribute.IK, lock_source=False,
                          lock_destination=False)

    def _connect_switch_anim_shapes_visibility(self, switch_anim,
                                               ik_anim_attr):
        fk_anim_attr = self._get_reversed_attr(ik_anim_attr)
        for i, shape in enumerate(switch_anim.getShapes()):
            pm.connectAttr(source=ik_anim_attr if i > 2 else fk_anim_attr,
                           destination=shape.v)

    def _get_switch_transform_ref_limb(self):
        children = self.children
        if not children:
            return self

        if self.limb.build_type in (PymonkEnum.CLAVICLE, PymonkEnum.HIP):
            for child in children:
                if child.type in (PymonkEnum.ARM, PymonkEnum.LEG):
                    return child
        return self

    def _place_switch_anim_null(self, switch_anim_null, length):
        self._offset_item_along_axis(switch_anim_null, self.limb.up_vector,
                                     length)
        pm.xform(switch_anim_null, ws=True, ro=(0, 0, 0))

    def _create_switch_anim(self):
        """
        Create a controller that allows to switch between ik and fk at the
        base of the limb.
        """
        switch_anim = self.switch_anim
        assert not switch_anim, f'Expected no switch_anim, got: {switch_anim}'

        skin_joints = self.limb.skin_joints
        base_skin_joint = skin_joints[0]

        # base_skin_joint_radius = base_skin_joint.radius.get()
        # scale = [base_skin_joint_radius, ] * 3

        parent = self.get_best_fk_anim_parent(self.parent)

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
        switch_anim = self._create_ik_anim(
                'switch',
                shape_preset=ShapePreset.KINEMATICS,
                shape_direction=DEFAULT_WORLD_UP_AXIS,
                color=self.limb.switch_color,
                parent=switch_anim_null,
                matrix=matrix,
                scale=scale)
        self.connect_single(switch_anim, LimbAttribute.SWITCH_ANIM,
                            plug_name=LimbAttribute.LIMB_PART_LABEL)

        self._place_switch_anim_null(switch_anim_null, switch_offset_length)

        self._lock_xform_attributes(switch_anim)
        ik_anim_attr = add_model_attribute(f'{switch_anim}', LimbAttribute.IK)
        self._connect_switch_anim_shapes_visibility(switch_anim, ik_anim_attr)
        self._connect_switch_attributes(ik_anim_attr)
        return switch_anim

    def _connect_switch_attribute_to_root_switch_anim(self):
        """
        Add a new attribute to the root's self.display_anim controller and
        connect it into the self.switch_anim.ik attribute
        """
        display_anim = self.display_anim
        # add_attr(self.display_anim, 'separator', ln=f'{self.label}_ik_ctrl')
        add_separator(display_anim,f'{self.limb.unique_label}_ik_ctrl')
        # remote_ik_attr = add_attr(self.display_anim, 'double', ln=IK,
        #                           min_value=0, max_value=1)
        remote_ik_attr = add_model_attribute(f'{display_anim}',
                                             LimbAttribute.IK)
        switch_anim_ik_attr = pm.PyNode(f'{self.switch_anim}.'
                                        f'{LimbAttribute.IK}')
        switch_anim_ik_attr.set(lock=False)
        pm.connectAttr(remote_ik_attr, switch_anim_ik_attr)
        switch_anim_ik_attr.set(lock=True)

    def _create_ik_base_anim(self):
        """
        Create an anim controller that allows to offset the ik chain's root
        joint position.
        """
        parent_limb = self.parent
        root_ik_jnt = self.limb.ik_joints[0]
        parent_node = self.get_best_fk_anim_parent(parent_limb)
        matrix = pm.xform(root_ik_jnt, q=True, ws=True, matrix=True)
        null = self._create_null('ik_anim', parent=parent_node, matrix=matrix)
        scale = (root_ik_jnt.radius.get(),) * 3
        ik_base_anim = self._create_ik_anim('ik',
                                            shape_preset=ShapePreset.SQUARE,
                                            parent=null, scale=scale,
                                            matrix=matrix)
        self.connect_single(ik_base_anim, LimbAttribute.IK_BASE_ANIM)
        pm.pointConstraint(self.limb.ik_base_anim, root_ik_jnt)

    def _create_ik_tip_anim(self):
        """
        Create a controller for last ik_joint and parent all the limbs's ik
        handles to it.
        """
        joint = self.limb.ik_joints[-1]
        radius = joint.radius.get()
        matrix = pm.xform(joint, q=True, ws=True, matrix=True)
        ik_tip_anim_null = self._create_null(
                'ik_tip', parent=self.root.last_root_controller,
                matrix=matrix)
        ik_tip_anim = self._create_ik_anim(
            'ik', shape_preset=ShapePreset.SQUARE, parent=ik_tip_anim_null,
            scale=[radius, ] * 3, matrix=matrix)
        self.connect_single(ik_tip_anim,
                                          LimbAttribute.IK_TIP_ANIM)
        pm.parentConstraint(self.limb.ik_tip_anim, joint)

    def _rig_fk_attr(self):
        """
        Connect the MayaLimbModel's "fk" attribute that reverses the ik
        attribute
        """
        reversed_ik_attr = self._get_reversed_attr(self.limb.ik_attr)
        fk_attr = pm.PyNode(f'{self.limb.model}.{LimbAttribute.FK}')
        self.connect_attr(reversed_ik_attr, fk_attr)
        self.limb.ik_attr.set(0)

    def _get_solver_type(self):
        ik_joints_amount = len(self.limb.ik_joints)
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

        start_joint = self.limb.ik_joints[0]
        end_joint = self.limb.ik_joints[-1]
        matrix = pm.xform(end_joint, q=True, ws=True, matrix=True)
        ik_handle_null = self._create_null('ikHandle', matrix=matrix)

        name = self.get_name(MayaDgType.IK_HANDLE)
        solver = self._get_solver_type()
        ik_handle, effector = pm.ikHandle(sj=start_joint, ee=end_joint,
                                          solver=solver, n=name)
        pm.hide(ik_handle)
        self.connect_multi(ik_handle, LimbAttribute.IK_HANDLES)

        pm.parent(ik_handle, ik_handle_null)
        self.connect_single(ik_handle_null, LimbAttribute.IK_HANDLE_NULL)

    def _create_ik_pv(self):
        """
        Create an ik pole vector controller base on FK PoleVector (self.fk_pv).
        """
        fk_pv_position = get_world_position(f'{self.fk_pv}')
        matrix = get_matrix_from_position(fk_pv_position)
        radius = self.limb.ik_joints[1].radius.get()
        pv_null = self._create_null(extra_part='pv', matrix=matrix,
                                    parent=self.ik_anim_grp)
        ik_pv_anim = self._create_ik_anim(extra_part='pv', matrix=matrix,
                                          parent=pv_null, scale=(radius, ) * 3,
                                          shape_preset=ShapePreset.AXES)
        self.connect_single(ik_pv_anim, LimbAttribute.IK_PV_ANIM)
        pm.poleVectorConstraint(self.limb.ik_pv_anim,
                                self.limb.ik_handles[0])

    def _create_ik_handle_anim(self):
        """
        TODO - Remove (DEPRECATED)
        Create a controller to drive the ikHandle.
        """
        ik_handle = self.limb.ik_handle
        kwargs = {'matrix': get_world_matrix(ik_handle)}
        extra_part = LimbAttribute.IK
        ik_anim_null = self._create_null(extra_part, parent=self.ik_anim_grp,
                                         **kwargs)
        ik_tip_anim = self._create_ik_anim(extra_part, parent=ik_anim_null,
                                           shape_preset=ShapePreset.SQUARE,
                                           **kwargs)
        self.connect_single(ik_tip_anim, LimbAttribute.IK_TIP_ANIM)
        pm.pointConstraint(ik_tip_anim, ik_handle)

    def _ik_fk_blend(self, ik_jnt, fk_jnt, skin_jnt, i):
        """
        Create a blendColor node to help switch between two source transforms
        to drive a third item's transforms.
        """
        ik_attr = self.limb.ik_attr
        for attr in 'trs':
            blended_attr = self._get_blended_double3_attr(
                    ik_jnt, fk_jnt, attr, blender=ik_attr,
                    extra_part=f'{i}_{attr}_ik_fk')
            pm.connectAttr(blended_attr, f'{skin_jnt}.{attr}', force=True)

    def _blend_joint_chains(self):
        """
        Run the _ik_fk_blend method on each joints along ik, fk and
        extended_skin_joints chains.
        """
        for i, (ik, fk, skin) in enumerate(
                zip(self.limb.ik_joints, self.limb.fk_joints,
                    self.limb.extended_skin_joints)):
            self._ik_fk_blend(ik, fk, skin, i)

    def _rig_visibility(self):
        """
        Connect the ik and fk attributes to the corresponding controllers
        shapes visibility attribute.
        """
        for ik_anim in self.limb.ik_anims:
            try:
                if ik_anim == self.switch_anim:
                    continue
            except MissingLimbModelAttributeError as e:
                LOGGER.warning(str(e))
            for shape in ik_anim.getShapes():
                self.connect_attr(LimbAttribute.IK, shape.visibility)

        for fk_anim in self.limb.fk_anims:
            for shape in fk_anim.getShapes():
                self.connect_attr(LimbAttribute.FK, shape.visibility,
                                  lock_source=True)

    @unlock_limb_model
    def _connect_follower_ik_attr(self, follower: MayaLimb):
        follower_ik_attribute = follower.ik_attr
        # ik_attr = self.limb.ik_attr
        try:
            self.connect_attr(follower_ik_attribute, LimbAttribute.IK)
        except Exception as e:
            LOGGER.info(f'{e}')
        # if ik_attr not in pm.listConnections(follower_ik_attribute, p=True):
        #
        # else:
        #     LOGGER.info(f'Ik connection of {follower_ik_attribute} -> '
        #                 f'{ik_attr} has already been made.')

    def _create_reverse_ik_tip_anim(self):
        """
        Create a controller for last ik_joint and parent all the limbs' ik
        handles to it.
        """
        joint = self.limb.ik_joints[-1]
        radius = joint.radius.get()
        kwargs = {'matrix': get_world_matrix(f'{joint}')}
        base_name = 'reverse_ik'
        ik_root_null = self._create_null(f'{base_name}_root_anim',
                                         parent=self.root.anim_grp, **kwargs)
        self.connect_single(ik_root_null, LimbAttribute.IK_ROOT_NULL)
        offset_null = self._create_null(f'{base_name}_anim_offset',
                                        parent=self.ik_root_null, **kwargs)
        self.connect_single(offset_null, LimbAttribute.IK_OFFSET_NULL)

        self.foot_reverse_ik_anim = self._create_ik_anim(
                base_name, shape_preset=ShapePreset.SQUARE,
                scale=(radius, ) * 3, parent=self.ik_offset_null, **kwargs)
        self.foot_reverse_ik_anim.t.set(lock=True)
        self.foot_reverse_ik_anim.r.set(lock=True)
        self.foot_reverse_ik_anim.s.set(lock=True)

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
                pm.parent(ik_handles, self.limb.ik_anims[-1])
            self._connect_follower_ik_attr(follower)

    def _get_default_scalable_length_attr(self, start_item: Transform,
                                          end_item: Transform,
                                          extra_part: str=None) -> Attribute:
        """
        Multiply given length attr by a global scale attribute and return the
        output attribute
        Args:
            start_item: start item transform to calculate distance from.
            end_item: end item transform to calculate distance from.
            extra_part:

        Returns:
            scalable default length attribute
        """
        mult = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                 extra_part=extra_part)
        length_value = get_distance_between_items(start_item, end_item)
        mult.input1.set(length_value)
        pm.connectAttr(self.root.global_scale_attr, mult.input2)
        return mult.output

    def _get_flex_stretch_attr(self,
                               stretch_ratio_attr: Attribute) -> Attribute:
        """
        Get a conditional stretch_ratio that never goes below 1 (flex mode).
        Args:
            stretch_ratio_attr: stretch ration attribute (1 for no stretch)

        Returns:
            Conditional stretch value (1 in flex mode, stretch_ratio in
            stretch_mode)
        """
        cnd = self._create_node(MayaDgType.CONDITION,
                                extra_part='flex_stretch')
        pm.connectAttr(stretch_ratio_attr, cnd.firstTerm)
        cnd.secondTerm.set(1.0)
        cnd.operation.set(3)
        pm.connectAttr(stretch_ratio_attr, cnd.colorIfTrueR)
        cnd.colorIfFalseR.set(1.0)
        return cnd.outColorR

    def _get_blended_flex_stretch_attr(
            self, flex_stretch_attr: Attribute) -> Attribute:
        """
        Return a blended attribute with two extreme values:
        - flex_stretch_attr for stretch_amount_attr = 1
        - 1 for stretch_amount_attr = 0
        Args:
            flex_stretch_attr: flex stretch attribute

        Returns:
            blended attribute
        """
        blend = self._create_node(MayaDgType.BLEND_COLORS,
                                  extra_part='flex_stretch')
        self.connect_attr(self.limb.stretch_amount_attr, blend.blender)
        pm.connectAttr(flex_stretch_attr, blend.color1R)
        blend.color2R.set(1.0)
        return blend.outputR

    def _get_blended_pin_attrs(
            self, pin_ratio_attrs: List[Attribute],
            blended_flex_stretch_attr: Attribute) -> Tuple[Attribute, Attribute]:
        """
        Return a blended attribute with two extreme values:
        - pin_ratio_attrs for pin_amount_attr = 1
        - blended_flex_stretch_attr for pin_amount_attr = 0
        Args:
            pin_ratio_attrs: pin_ratio attributes for first and second joints.
            blended_flex_stretch_attr: blended_flex_stretch attribute.

        Returns:
            Blended pin attributes.
        """
        blend = self._create_node(MayaDgType.BLEND_COLORS, extra_part='pin')
        pm.connectAttr(self.limb.pin_amount_attr, blend.blender)
        pm.connectAttr(pin_ratio_attrs[0], blend.color1R)
        pm.connectAttr(pin_ratio_attrs[1], blend.color1G)
        pm.connectAttr(blended_flex_stretch_attr, blend.color2R)
        pm.connectAttr(blended_flex_stretch_attr, blend.color2G)
        return blend.outputR, blend.outputG

    def _get_length_offset_add_attr(self, length_offset_attr: Attribute,
                                    extra_part: str=None) -> Attribute:
        """
        Get an add attribute
        Args:
            length_offset_attr:
            extra_part:

        Returns:
            Attribute wich value is equal to: input1 + 1
        """
        if extra_part is None:
            extra_part = ''

        add = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR,
                                extra_part=f'length{extra_part}_offset')
        pm.connectAttr(length_offset_attr, add.input1)
        add.input2.set(1.0)
        return add.output

    def _get_length_offset_mult_attr(self, blended_pin_attr: Attribute,
                                     length_offset_attr: Attribute,
                                     extra_part: str=None) -> Attribute:
        """
        Return a multiplied attribute of blended_pin_attr with
        length_offset_attr.
        Args:
            blended_pin_attr: blended pin attribute.
            length_offset_attr: length offset attribute.
            extra_part: segment index.

        Returns:
            blended_pin_attr * length_offset_attr.
        """
        if extra_part is None:
            extra_part = ''

        mdl = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                extra_part=f'length{extra_part}_offset')
        pm.connectAttr(blended_pin_attr, mdl.input1)
        pm.connectAttr(length_offset_attr, mdl.input2)
        return mdl.output

    def _get_joint_stretch_input_attr(self, joint: Joint) -> Attribute:
        """
        Return the appropriate scale axis attribute for stretching connection,
        based on self.aim_vector.
        Args:
            joint: joint that should receive scale stretching.

        Returns:
            Appropriate scale axis stretch attribute.
        """
        axis = get_axis_from_vector([abs(_) for _ in self.limb.aim_vector])
        return pm.PyNode(f'{joint}.s{axis}')

    def _connect_ik_joint_scale(self, length_offset_mult_attr, joint):
        joint_stretch_input_attr = self._get_joint_stretch_input_attr(joint)
        pm.connectAttr(length_offset_mult_attr, joint_stretch_input_attr)

    def _connect_stretch_ratio_attr(self, joint: Joint,
                                    stretch_ratio_attr: Attribute,
                                    mass_conservation_attr: Attribute):
        """
        Connect given stretch_ratio_attr into on scale of given joint and
        given mass_compensation_attr into the other two scales.
        Args:
            joint: joint to be scale
            stretch_ratio_attr: stretch ratio attribute
            mass_conservation_attr: mass compensation attribute

        Returns:

        """
        axis_name = self.limb.abs_aim_vector_name
        stretch_attr = pm.PyNode(f'{joint}.s{axis_name}')
        pm.connectAttr(stretch_ratio_attr, stretch_attr)
        axes_left = list(AXES)
        axes_left.pop(axes_left.index(axis_name))
        for mass_conservation_axis in axes_left:
            conservation_attr = pm.PyNode(f'{joint}.s{mass_conservation_axis}')
            pm.connectAttr(mass_conservation_attr, conservation_attr)

    # def _get_mass_conservation_attr(self, stretch_ratio_attr, i):
    #     """
    #     Create node to calculate the mass_conservation value from given
    #     stretch_ratio_attr and return its resulting value attribute, such as
    #     f(x) = 1/√x
    #     :param stretch_ratio_attr:
    #     :type stretch_ratio_attr:
    #     :param i: index (-1 for total)
    #     :type i: int
    #     :return: mass conservation attribute that compensate the volume lost
    #     proportionally to given stretch attr's value.
    #     :rtype: pm.Attribute
    #     """
    #     # get sqrt
    #     sqrt_extra_part = self._get_extra_part('sqrt', i)
    #     sqrt_md = self._create_node(MayaNodeType.MULTIPLY_DIVIDE,
    #                                 extra_part=sqrt_extra_part)
    #     sqrt_md.operation.set(3)  # set to power
    #     pm.connectAttr(stretch_ratio_attr, sqrt_md.input1X)
    #     sqrt_md.input2X.set(0.5)  # pow 0.5 for square root
    #
    #     # get inverse
    #     inv_extra_part = self._get_extra_part('inv', i)
    #     inv_md = self._create_node(MayaNodeType.MULTIPLY_DIVIDE,
    #                                extra_part=inv_extra_part)
    #     inv_md.operation.set(2)  # set to divide
    #     inv_md.input1X.set(1)  # 1/x for inverse
    #     pm.connectAttr(sqrt_md.outputX, inv_md.input2X)
    #
    #     mass_conservation_attr = inv_md.outputX
    #     return mass_conservation_attr

    def _get_total_length_attr(self, length_attr1: Attribute,
                               length_attr2: Attribute) -> Attribute:
        """
        Create an addDoubleLinear node to add given length_attr1 and
        length_attr2.
        Args:
            length_attr1: first length attribute to add
            length_attr2: second length attribute to add

        Returns:
            sum attribute of length_attr1 + length_attr2
        """
        adl = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR,
                                extra_part='total_length')
        pm.connectAttr(length_attr1, adl.input1)
        pm.connectAttr(length_attr2, adl.input2)
        return adl.output

    def _get_default_length_attr(self, length: float) -> Attribute:
        """
        Create an addDoubleLinear node to add given length_attr1 and
        length_attr2.
        Args:
            length: limb's length value

        Returns:
            sum attribute of length_attr1 + length_attr2
        """
        assert length and type(length) is float, ('Expected a strictly '
                                                  'positive float length, '
                                                  f'got: {length}.')
        adl = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR,
                                extra_part='total_length')
        adl.input1.set(length)
        adl.input2.set(1.0)
        return adl.output

    def _connect_ik_pv_attributes(self):
        pin_anim_attr = add_model_attribute(f'{self.limb.ik_pv_anim}',
                                            LimbAttribute.PIN_AMOUNT)
        pm.connectAttr(pin_anim_attr, self.limb.pin_amount_attr)

    def _connect_mass_comp_attribute(self):
        self._initialize_attribute(LimbAttribute.MASS_COMP_AMOUNT)
        mass_comp_anim_attr = add_model_attribute(
                f'{self.switch_anim}', LimbAttribute.MASS_COMP_AMOUNT)
        pm.connectAttr(mass_comp_anim_attr, self.limb.mass_comp_amount_attr)

    def _add_stretch_and_squash(self):
        """
        Add stretch feature on the ik limbs.
        """
        ik_joints = self.limb.ik_joints
        ik_handles = self.limb.ik_handles
        ik_handles_amount = len(ik_handles)
        if ik_handles_amount > 1:
            raise IndexError(f'Expected a single ikHandle, got: '
                             f'{ik_handles_amount}.')
        ik_handle = ik_handles[0]
        ik_handle_null = self.ik_handle_null
        ik_root_position_transform = self.limb.ik_base_anim
        chain_length = len(ik_joints)
        ik_pv_anim = self.limb.ik_pv_anim
        if len(ik_joints) > 3:
            raise IndexError(f'Expected a 3 joints chain, got {chain_length}.')

        # Create MayaLimbModel control attributes
        settings = (LimbAttribute.STRETCH_AMOUNT,
                    LimbAttribute.PIN_AMOUNT,
                    LimbAttribute.LENGTH1_OFFSET,
                    LimbAttribute.LENGTH2_OFFSET)
        for attr_model in settings:
            try:
                self.limb.attribute.add(attr_model)
            except AttributeNameError as e:
                LOGGER.warning(str(e))

        # get length1 and length2 global scale multDoubleLinear (default
        # length * global
        # scale)
        if len(ik_joints) == 3:

            settings = ((ik_joints[0], ik_joints[1],
                         ik_root_position_transform, ik_pv_anim),
                        (ik_joints[1], ik_joints[2],
                         ik_pv_anim, ik_handle_null))

            default_length_attrs = []
            pin_ratio_attrs = []
            for i, (len_start, len_end, pin_start, pin_end) in enumerate(
                    settings):

                extra_part = self._get_extra_part('global_scale', i)
                default_length_attr = self._get_default_scalable_length_attr(
                    len_start, len_end, extra_part=extra_part)

                # get pin lengths (lengths to match for full pin)
                extra_part = self._get_extra_part('length', i)
                pin_length_attr = self._get_length_attr(
                    ik_root_position_transform, ik_pv_anim,
                    extra_part=extra_part)

                extra_part = self._get_extra_part('stretch_ratio', i)
                pin_ratio_attr = self._get_stretch_ratio_attr(
                    pin_length_attr, default_length_attr,
                        extra_part=extra_part)
                default_length_attrs.append(default_length_attr)
                pin_ratio_attrs.append(pin_ratio_attr)

            # get total_rest_length addDoubleLinear node to add both lengths
            total_length_attr = self._get_total_length_attr(
                *default_length_attrs)

        else:
            total_length_attr = self._get_default_length_attr(self.limb.length)
            pin_ratio_attrs = [None, None]

        # get stretch length (length to match for full stretch)
        extra_part = self._get_extra_part('length', -1)
        stretch_length_attr = self._get_length_attr(ik_root_position_transform,
                                                    ik_handle_null,
                                                    extra_part=extra_part)

        extra_part = self._get_extra_part('stretch_ratio', -1)
        stretch_ratio_attr = self._get_stretch_ratio_attr(
            stretch_length_attr, total_length_attr, extra_part=extra_part)

        # get a conditional stretch_ratio that never goes below 1 (flex mode).
        flex_stretch_attr = self._get_flex_stretch_attr(stretch_ratio_attr)

        blended_flex_stretch_attr = self._get_blended_flex_stretch_attr(
            flex_stretch_attr)

        if all(pin_ratio_attrs):
            blended_pin_attrs = self._get_blended_pin_attrs(
                pin_ratio_attrs, blended_flex_stretch_attr)
            length_offset_attrs = (self.limb.length1_offset_attr,
                                   self.limb.length2_offset_attr)
            for i, (pin_attr, len_off_attr) in enumerate(
                    zip(blended_pin_attrs, length_offset_attrs)):
                j = str(i + 1)
                length_offset_attr = self._get_length_offset_add_attr(
                    len_off_attr, extra_part=j)
                length_offset_mult_attr = self._get_length_offset_mult_attr(
                    pin_attr, length_offset_attr, extra_part=j)
                self._connect_ik_joint_scale(length_offset_mult_attr,
                                             ik_joints[i])
        if self.limb.ik_pv_anim:
            self._connect_ik_pv_attributes()
        self._connect_mass_comp_attribute()

    def _get_ik_anims(self) -> List[Transform]:
        """
        Returns:
            List of ik animation controllers in the order: [base, pv, switch].
        """
        ik_base_anim = self.limb.ik_base_anim
        ik_pv_anim = self.limb.ik_pv_anim
        switch_anim = self.switch_anim

        ik_anims = [ik_base_anim, ]
        if ik_pv_anim:
            ik_anims.append(ik_pv_anim)
        if switch_anim:
            ik_anims.append(switch_anim)
        return ik_anims

    def _connect_stretch_attributes(self):
        """
        Get the list of stretch control attributes from AttributesEnum,
        and for each follower of self.pymel_limbs, duplicate those attributes
        from follower to self.ik_anim and then connects them backward,
        from self.ik_anim.attr to follower.attr.
        """
        ik_anims = self._get_ik_anims()
        for follower in self.followers:
            self._connect_follower_stretch_attribute(follower, ik_anims)

    def _lock_attribute(self, destination_attr):
        """
        Lock either a given full attribute (node name . attribute name) or an
        attribute from the limb models (by default if only an attribute name
        is provided)
        Args:
            destination_attr: full attribute or only attribute name (str)
        """
        try:
            destination_attr = pm.PyNode(destination_attr)
        except pm.MayaNodeError:
            destination_attr = self.limb.attribute.get(destination_attr)
        destination_attr.set(lock=True)

    def _connect_ik_state(self, lock_destination=True):
        """
        Identify the ik_leader_limb (first parent limbs with a switch anim),
        and connects ik state from it.
        """
        model = self.limb.model
        leader_ik_limb = self.get_leader_ik_attr_recursive(self.limb,
                                                           return_limb=True)
        if leader_ik_limb == model:
            raise RuntimeError('ik_leader_limb should always be different '
                               f'from models: {model}.')
        try:
            self.connect_attr(leader_ik_limb.ik_attr, LimbAttribute.IK,
                              lock_destination=lock_destination)
        except RuntimeError as e:
            LOGGER.warning(str(e))
            if lock_destination:
                # self._lock_attribute(LimbAttribute.IK)
                self.limb.attribute.lock(LimbAttribute.IK)
        try:
            self.connect_attr(leader_ik_limb.fk_attr, LimbAttribute.FK)
        except RuntimeError as e:
            LOGGER.warning(str(e))

    def _create_ik_offset_anim(self, scale, matrix):
        ik_base_anim = self.limb.ik_base_anim
        ik_offset_anim = self._create_ik_anim(
                'ik_offset', shape_preset=ShapePreset.FOCUS,
                parent=ik_base_anim, scale=scale, matrix=matrix)
        self.connect_single(ik_offset_anim,
                                          LimbAttribute.IK_OFFSET_ANIM)
        offset_visibility_attr = add_attr(ik_base_anim, MayaAttributeType.BOOL,
                                          ln=LimbAttribute.OFFSET_VISIBILITY,
                                          dv=False)
        connect_attributes(offset_visibility_attr, ik_offset_anim.v)
        return ik_offset_anim
    # endregion
