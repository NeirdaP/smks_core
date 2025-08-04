from typing import List, Tuple, Union, Optional

from maya import cmds

import pymel.core as pm
from pymel.core import Attribute, PyNode
from pymel.core.nodetypes import Joint, Transform

from smks_core.src.exceptions import (RigModeError, RadiusValueError)

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_proxy_builder\
    import SkinProxyRigBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.related_limb import (
    get_inverse_scale_from_transform)

from smks_core.src.python.maths.constants import AXES_VEC

from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.nodes.dg.matrix_nodes import (
    add_target_to_blend_matrix_node)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.nodes.xforms.enums import MayaXform, RotateOrder
from smks_core.src.maya.nodes.dg.enums import MayaDgType

from smks_core.src.maya.nodes.dag.shapes.colors.utils import (
    copy_color_settings)
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)

from smks_core.src.maya.nodes.xforms.pymel import (create_base_joint,
                                                   create_fk_joint,
                                                   create_ik_joint,
                                                   set_limits)

from smks_core.src.maya.rigging.constants import (DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_FK_CONTROLLER)
from smks_core.src.maya.rigging.enums import RigMode
from smks_core.src.maya.rigging.reset_attributes import (
    store_reset_data_for_all_attributes)

from smks_core.src.maya.rigging.curve_tools import copy_curve_shape
from smks_core.src.maya.rigging.display import set_auto_color

from smks_core.src.pymonk.core.exceptions.builders import (
    ExistingTipJointError, MultipleConnectionsError,
    MissingBendExtremeAnimNullError)
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.builders.exceptions import (
    NoSkinJointsError)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs, is_only_child)
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_best_fk_anim_parent, get_switch_anim_recursive)
from smks_core.src.pymonk.core.maya.builders.rig_builders._maya_rig_builder\
    import _MayaRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.python.object_types import check_type


class _BaseRigBuilder(_MayaRigBuilder):

    @staticmethod
    def _get_extra_part(name_suffix, i):
        """

        Args:
            name_suffix:
            i (int):

        Returns:

        """
        if i == -1:
            return f'total_{name_suffix}'
        else:
            return f'{name_suffix}{i}'

    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.BLEND_SKIN_JOINTS,
                                      LimbAttribute.IK_JOINTS,
                                      LimbAttribute.FK_ANIM_NULLS,
                                      LimbAttribute.IK_ANIMS,
                                      LimbAttribute.TIP_JOINT,
                                      LimbAttribute.REMOTE_SKIN_JOINTS})
        self._setting_attributes = {LimbAttribute.IK_ANIMS,
                                    LimbAttribute.MICRO_ANIMS,
                                    LimbAttribute.LEADER_ANIMS,
                                    LimbAttribute.LIMB_GEOMETRIES}
        self._guides = None
        self._fk_attr = None
        self._switch_anim = None
        self._tip_guide_matrix = None
        self._skin_proxy_builder = SkinProxyRigBuilder(limb)

    # region Properties
    @property
    def root_fix_skin(self):
        assert self.root.fix_skin, ('Expected a self.root.fix_skin, '
                                    f'got: {self.root.fix_skin}')
        return self.root.fix_skin

    @property
    def blend_skin_grp(self):
        return self.root.blend_skin_grp

    @property
    def left_handed_scale_grp(self):
        return self.root.left_handed_scale_grp

    @property
    def guides(self):
        if self._guides is None:
            self._guides = self.limb.guides
        return self._guides

    @property
    def guide_joints(self):
        return self.limb.guide_joints

    @property
    def guide_joint(self) -> Transform:
        return self.guide_joints[0]

    @property
    def guide_joint_name(self) -> str:
        return self.limb.guide_joint_names[0]

    @property
    def tip_guide_matrix(self):
        if self._tip_guide_matrix is None:
            self._tip_guide_matrix = get_world_matrix(self.tip_guide_name)
        return self._tip_guide_matrix

    @property
    def tip_joint(self):
        return self.limb.tip_joint

    @property
    def effective_tip_joint(self):
        try:
            tip_joint = self.tip_joint
            if tip_joint:
                return tip_joint
        except MissingLimbModelAttributeError as e:
            LOGGER.warn(str(e))

        skin_joints = self.skin_joints
        if not skin_joints:
            raise NoSkinJointsError(f'Expected skin_joints, got: '
                                    f'{skin_joints}.')
        return skin_joints[-1]

    @property
    def skin_joints(self):
        return self.limb.skin_joints

    @property
    def first_skin_joint(self):
        return self.limb.skin_joints[0]

    @property
    def extended_skin_joints(self):
        return self.limb.extended_skin_joints

    @property
    def remote_skin_joints(self):
        return self.limb.remote_skin_joints

    @property
    def effective_skin_joints(self):
        return self.limb.effective_skin_joints

    @property
    def limb_geometries(self):
        return self.limb.elements.get_multi(LimbAttribute.LIMB_GEOMETRIES)

    @property
    def bend_extreme_anim_nulls(self):
        return self.limb.bend_extreme_anim_nulls

    @property
    def leader_anim_nulls(self):
        bend_anim_nulls = self.limb.bend_anim_nulls
        leader_anim_nulls = list(bend_anim_nulls)
        bend_extreme_anim_nulls = self.bend_extreme_anim_nulls
        extreme_amount = len(bend_extreme_anim_nulls)
        assert extreme_amount == 2, (f'Expected 2 extreme bend anim nulls, '
                                     f'got {extreme_amount}: '
                                     f'{bend_extreme_anim_nulls}.')
        leader_anim_nulls.insert(0, bend_extreme_anim_nulls[0])
        leader_anim_nulls.append(bend_extreme_anim_nulls[-1])
        return leader_anim_nulls

    @property
    def blend_skin_joint_attrs(self) -> List[Attribute]:
        return [PyNode(f'{_}.{LimbAttribute.ORIENT_BLEND}')
                for _ in self.limb.blend_skin_joints]

    @property
    def is_attached_to_skeleton(self):
        """
        Returns (bool):
            True if parent limb's rig mode is set to Parent Constraint,
            False otherwise.
        """
        return self.parent.rig_mode == RigMode.PARENT_CONSTRAINT

    @property
    def children_anims_anchor(self):
        return self.limb.get_single(LimbAttribute.CHILDREN_ANIMS_ANCHOR)

    @property
    def fk_chain_connected_anim_nulls(self):
        return self.limb.fk_chain_connected_anim_nulls

    @property
    def is_only_child(self):
        return is_only_child(self.limb)

    @property
    def anim_anchor_source_joint(self):
        return self.effective_tip_joint

    @property
    def fk_anims(self):
        return self.limb.fk_anims

    @property
    def ik_anims(self):
        return self.limb.ik_anims

    @property
    def ik_offset_anim(self):
        return self.limb.ik_offset_anim

    @property
    def first_fk_anim(self):
        return self.fk_anims[0]

    @property
    def last_fk_anim(self) -> Transform:
        return self.fk_anims[-1]

    @property
    def switch_anim(self):
        return get_switch_anim_recursive(self.limb)

    @property
    def skin_proxy_builder(self):
        return self._skin_proxy_builder
    # endregion

    # region Public Methods
    def get_child_of_type(self, limb_type):
        children = get_children_limbs(self.limb)
        if not children:
            LOGGER.info('No children, returning None')
            return None
        elif len(children) == 1:
            only_child = children[0]
            LOGGER.info(f'returning only_child: {only_child}')
            return only_child
        else:
            for child in children:
                LOGGER.info(f'child: {child}')
                child_type = child.type
                LOGGER.info(f'child_type: {child_type}')
                if child_type == limb_type:
                    LOGGER.info(f'child_type {child_type} == limb_type '
                                f'{limb_type}.')
                    LOGGER.info(f'returning child: {child}')
                    return child
            LOGGER.info('No matching child among children, returning None.')
            return None
    # endregion

    # region Private Methods
    def _create_groups(self):
        """
        Create self.ik_anim_grp and self.limb_system_grp.
        """
        pass

    def _pre_build(self):
        """
        Write a message about running current Builder.
        """
        LOGGER.info(f'Running {self}...')

    def _create_fk_joint(
            self,
            extra_part: str,
            parent: Transform=None,
            matrix: List[float]=MAYA_IDENTITY,
            radius: float=1.0,
            rotate_order: RotateOrder=RotateOrder.XYZ,
            pymonk_type: CustomAttribute=LimbAttribute.FK_JOINTS,
            inverse_scale: bool=True) -> Joint:
        """
        Create a joint named after label and side
        Args:
            extra_part: extra string to be added to the name after side and
            limb_name.
            parent: transform parent (optional)
            matrix: transformation matrix to apply to item after creation (
            optional)
            radius:
            pymonk_type: type of PymelLimb element to be connected to.
            Default is Ae.SKIN_JOINTS (optional)
            inverse_scale:

        Returns:

        """
        joint = create_fk_joint(core_name=self.naming.core_name,
                                side=self.naming.side,
                                matrix=matrix, extra_part=extra_part,
                                parent=parent,
                                radius=radius,
                                rotate_order=rotate_order,
                                naming_convention=self.naming_convention,
                                inverse_scale=inverse_scale)
        self.connect_multi(joint, pymonk_type)
        return joint

    def _create_ik_joint(self,
                         extra_part: str,
                         parent: Transform=None,
                         matrix: List[float]=None,
                         radius: float=None,
                         rotate_order: RotateOrder=RotateOrder.XYZ,
                         pymonk_type: CustomAttribute=LimbAttribute.IK_JOINTS,
                         inverse_scale: bool=True) -> Joint:
        """
        Create a joint named after label and side
        Args:
            extra_part: extra string to be added to the name after side and
            limb_name.
            parent: transform parent (optional).
            matrix: transformation matrix to apply to item after creation (
            optional).
            radius:
            pymonk_type: type of PymelLimb element to be connected to.
            Default is Ae.IK_JOINTS (optional).

        Returns:
            Newly created joint
        """
        joint = create_ik_joint(core_name=self.naming.core_name,
                                side=self.naming.side,
                                matrix=matrix,
                                extra_part=extra_part,
                                parent=parent,
                                radius=radius,
                                rotate_order=rotate_order,
                                naming_convention=self.naming_convention,
                                inverse_scale=inverse_scale)
        self._initialize_joint_from_maya_limb_model(joint)
        self.connect_multi(joint, pymonk_type)
        return joint

    def _create_base_joint(self, name: str, parent: Transform=None,
                           matrix: List[float]=None, radius: float=1.0,
                           rotate_order: RotateOrder=RotateOrder.XYZ,
                           pymonk_type: CustomAttribute=None) -> Joint:
        """
        Create a joint named after label and side
        Args:
            name: extra string to be added to the name after side and
            limb_name.
            parent: transform parent (optional).
            matrix: transformation matrix to apply to item after creation (
            optional).
            radius:
            pymonk_type: type of PymelLimb element to be connected to.
            Default is Ae.SYSTEM_NODES (optional).

        Returns:
            Newly created joint
        """
        if pymonk_type is None:
            pymonk_type = LimbAttribute.SYSTEM_NODES

        joint = create_base_joint(matrix=matrix,
                                  extra_part=name,
                                  parent=parent,
                                  radius=radius,
                                  rotate_order=rotate_order,
                                  core_name=self.naming.core_name,
                                  naming_convention=self.convention,
                                  side=self.naming.side)
        self._initialize_joint_from_maya_limb_model(joint)
        self.connect_multi(joint, pymonk_type)
        return joint

    def _create_tip_joint(self):
        """
        Create a base tip joint based on tip_guide's position.
        """
        if self.limb.tip_joint:
            raise ExistingTipJointError(f'A Tip joint already exists for '
                                        f'{self}.')

        LOGGER.debug(f'Creating tip_joint for limb {self}...')
        source_joints = self.limb.skin_joints
        if not source_joints:
            source_joints = self.limb.remote_skin_joints
        parent = source_joints[-1]
        matrix = pm.xform(self.limb.tip_guide, q=True, ws=True, matrix=True)
        radius = parent.radius.get()
        rotate_order = get_transform_rotate_order(str(parent))
        kwargs = {'name': 'tip',
                  'parent': parent,
                  'radius': radius,
                  'matrix':matrix,
                  'rotate_order': rotate_order}
        self.limb.tip_joint = self._create_base_joint(**kwargs)

        tip_joint = self.tip_joint
        pm.makeIdentity(tip_joint, t=False, r=True, s=True, apply=True)
        tip_joint.jo.set(0, 0, 0)
        tip_joint.r.set(0, 0, 0)
        LOGGER.debug(f'tip_joint: {tip_joint}')

    def _create_ik_anim(self, extra_part: str,
                     shape_preset: ShapePreset=DEFAULT_FK_CONTROLLER,
                     scale: Union[List, Tuple]=DEFAULT_SCALE,
                     color: str=None,
                     line_width: float=PymonkEnum.CONTROLLER_WIDTH,
                     parent: Transform=None,
                     parent_controller: Transform=None,
                     matrix: List[float]=MAYA_IDENTITY,
                     transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
                     shape_direction: Tuple[int, int, int]=None,
                     rotate_order: RotateOrder=RotateOrder.ZXY,
                     # pymonk_type: CustomAttribute=LimbAttribute.IK_ANIMS
                        ):
        if color is None:
            color = self.limb.ik_color
        return self._create_anim(extra_part=extra_part,
                                 shape_preset=shape_preset, scale=scale,
                                 color=color, line_width=line_width,
                                 parent=parent,
                                 parent_anim=parent_controller,
                                 matrix=matrix, transform_type=transform_type,
                                 shape_direction=shape_direction,
                                 rotate_order=rotate_order,
                                 pymonk_type=LimbAttribute.IK_ANIMS)

    def _check_rig_mode_is_parent_constraint(self):
        """
        Raises:
            RigModeError: if self.limb.rig_mode is not
            RigMode.PARENT_CONSTRAINT
        """
        rig_mode = self.limb.rig_mode
        if not rig_mode == RigMode.PARENT_CONSTRAINT:
            raise RigModeError(
                f'Expected RigMode {RigMode.PARENT_CONSTRAINT}, '
                f'got: {rig_mode}.')

    def _check_rig_mode_is_connection(self):
        """
        Raises:
            RigModeError: if self.limb.rig_mode is not RigMode.CONNECTION
        """
        rig_mode = self.limb.rig_mode
        if not rig_mode == RigMode.CONNECTION:
            raise RigModeError(f'Expected RigMode {RigMode.CONNECTION}, '
                               f'got: {rig_mode}.')

    def _get_skin_joint_parent(self, parent):
        self._check_rig_mode_is_parent_constraint()

        if parent is None:
            parent = self._get_best_skin_joint_parent()
            LOGGER.info(f'parent: {parent}')

        rig_mode = self.limb.rig_mode
        if all([parent == self.skin_grp, rig_mode == RigMode.CONNECTION]):
            LOGGER.info(f'self.skin_grp: {self.skin_grp}')
            LOGGER.info(f'rig_mode: {rig_mode}')
            parent = self.root_fix_skin
            LOGGER.info(f'parent: {parent}')
        elif all([parent == self.skin_grp,
                  rig_mode == RigMode.PARENT_CONSTRAINT]):
            LOGGER.info(f'self.skin_grp: {self.skin_grp}')
            LOGGER.info(f'rig_mode: {rig_mode}')
            if self.is_valid_left_handed:
                parent = self._create_left_handed_group('skin',
                                                        parent=parent)
                LOGGER.info(f'parent: {parent}')
            else:
                parent = self.root.global_scale_grp
                LOGGER.info(f'parent: {parent}')

        LOGGER.info(f'parent: {parent}')
        return parent

    def _get_remote_skin_joint_parent(self, parent, i=None):
        self._check_rig_mode_is_connection()
        if parent is None:
            parent = self._get_best_remote_skin_joint_parent()
        if self.is_valid_left_handed:
            extra_part = 'skin'
            if i is not None:
                extra_part = f'{i}_skin'
            parent = self._create_left_handed_group(extra_part, parent=parent)

        LOGGER.info(f'parent: {parent}')
        return parent

    def _create_skin_joint(self,
                           extra_part: str,
                           radius: float=1.0,
                           parent: Transform=None,
                           matrix: List[float]=MAYA_IDENTITY,
                           rotate_order: RotateOrder=RotateOrder.XYZ,
                           inverse_scale: bool=True):
        LOGGER.info(f'Creating skin_joint for: {self.limb}')
        LOGGER.info(f'name: {extra_part}')
        LOGGER.info(f'parent: {parent}')
        return self._create_joint(extra_part,
                                  parent=parent,
                                  radius=radius,
                                  matrix=matrix,
                                  rotate_order=rotate_order,
                                  inverse_scale=inverse_scale)

    def _create_remote_skin_joint(self, extra_part: str,
                                  radius: float=1.0,
                                  parent: Transform=None,
                                  matrix: List[float]=MAYA_IDENTITY,
                                  rotate_order: RotateOrder=RotateOrder.XYZ,
                                  inverse_scale: bool=True):
        LOGGER.info(f'Creating remote_skin_joint for: {self.limb}')
        LOGGER.info(f'name: {extra_part}')
        LOGGER.info(f'parent: {parent}')
        return self._create_joint(extra_part, parent=parent, radius=radius,
                                  matrix=matrix, rotate_order=rotate_order,
                                  pymonk_type=LimbAttribute.REMOTE_SKIN_JOINTS,
                                  inverse_scale=inverse_scale)

    def _create_three_sided_skin_joints(self):
        raise NotImplementedError('Please implement.')

    def _create_single_sided_skin_joints(self):
        parent = None
        rig_mode = self.limb.rig_mode
        for i, guide_jnt in enumerate(self.limb.guide_joints):
            parent = self._create_single_sided_skin_joint(index=i,
                                                          guide_jnt=guide_jnt,
                                                          rig_mode=rig_mode,
                                                          parent=parent)

    def _create_single_sided_skin_joint(
            self, index: int, guide_jnt: Joint, rig_mode: int,
            parent: Optional[Union[Transform, Joint]],
            extra_part: Optional[str]=None, radius_factor:float=1.0,
            inverse_scale: bool=None):
        """

        Args:
            index: used to define default name and connect (or not) the
            parent's inverseScale attribute into the new joint's scale attr.
            guide_jnt: source joints to get world matrix from. Usually a
            guide_joint.
            rig_mode: Desired RigMode. Either PARENT_CONSTRAINT or CONNECTION
            are currently supported.
            parent: Optional parent transform both for automatic parenting and
            inverseScale connection (if index is 0 only).
            extra_part: Optional name string to ignore default name behavior.
            radius_factor: Optional radius multiplication factor.
            inverse_scale: Optional inverse scale state override. Defaults
            to None which means automatic mode.

        Returns:
            Newly created Joint

        Raises:
            RigModeError: if rig mode is not either RigMode.PARENT_CONSTRAINT
            or RigMode.CONNECTION.

        """
        if extra_part is None:
            extra_part = str(index + 1)

        if not 0.01 < radius_factor < 100:
            raise RadiusValueError('Expected a radius factor within the '
                                   f'range(0.01, 100), got: {radius_factor}.')

        guide_jnt_str = str(guide_jnt)
        matrix = get_world_matrix(guide_jnt_str)
        rotate_order = get_transform_rotate_order(guide_jnt_str)
        radius = guide_jnt.radius.get() * radius_factor

        if rig_mode == RigMode.PARENT_CONSTRAINT:
            parent = self._get_skin_joint_parent(parent)
            LOGGER.info(f'parent: {parent}')

            if inverse_scale is None:
                if index == 0:
                    inverse_scale = get_inverse_scale_from_transform(parent)
                else:
                    inverse_scale = True
            else:
                check_type(inverse_scale, bool,'inverse_scale')
            LOGGER.info(f'inverse_scale: {inverse_scale}')
            new_joint = self._create_skin_joint(extra_part=extra_part,
                                                radius=radius,
                                                parent=parent,
                                                matrix=matrix,
                                                rotate_order=rotate_order,
                                                inverse_scale=inverse_scale)

            # TODO - Remove later ----------------------------------------
            # check connections when inverse_scale is False
            LOGGER.info(f'new_joint: {new_joint}')
            scale_connections = pm.listConnections(new_joint.inverseScale)
            print_list(scale_connections, 'scale_connections')
            if not inverse_scale and scale_connections:
                raise RuntimeError('Expected no scale_connection got: '
                                   f'{len(scale_connections)}.')
            # TODO - Remove later ----------------------------------------

            return new_joint

        elif self.limb.rig_mode == RigMode.CONNECTION:
            parent = self._get_remote_skin_joint_parent(parent, i=index)
            return self._create_remote_skin_joint(extra_part=extra_part,
                                                  radius=radius,
                                                  parent=parent,
                                                  matrix=matrix,
                                                  rotate_order=rotate_order,
                                                  inverse_scale=True)
        else:
            raise RigModeError(f'Unsupported RigMode: {rig_mode}')

    def _print_skin_joints(self):
        print_list(self.skin_joints, 'self.skin_joints')
        print_list(self.remote_skin_joints, 'self.remote_skin_joints')
        print_list(self.extended_skin_joints, 'self.extended_skin_joints')

    def _print_transforms_scale(self, transforms):
        LOGGER.info(f'Printing {len(transforms)} transforms...')
        LOGGER.info(f'{self} self.left_handed: {self.left_handed}')
        for transform in transforms:
            LOGGER.info(f'transform: {transform} - scale: '
                        f'{pm.xform(transform, q=True, ws=True, s=True)}')

    def _create_skin_joints(self):
        """
        Create skin joints for every guide_joint the limbs has
        """
        if self.limb.is_three_sided:
            self._create_three_sided_skin_joints()
        else:
            self._create_single_sided_skin_joints()


    def _blend_matrices(self,
                        item_a: Transform,
                        item_b: Transform,
                        item_c: Transform,
                        i: int,
                        orient_only: bool=False):
        """
        Get a mixed orientation of item_a and item_b, at item_b's position
        to drive item_c's xform attributes (translations, rotations, scales).
        Example usage: - use it on arm_2_skin to get a blended orient of
        arm_2_skin and arm_1_skin's orient. Can be used to blend elbows bend
        orientation.
        Args:
            item_a:
            item_b:
            item_c:
            i: item index (for naming only)
            orient_only: Set to True, to use position from b

        Returns (pm.Attribute): blend leader attribute

        """
        name_a = item_a.nodeName()
        name_b = item_b.nodeName()
        mixed_name = f'{name_a}_{name_b}'

        if orient_only:  # mix pos from 'b' with orient from 'a'
            dm_a = self._get_decompose_matrix_node(item_a)
            dm_b = self._get_decompose_matrix_node(item_b)
            input_matrix = self._get_mixed_matrix(
                    dm_a, dm_b, extra_part=f'{i}_{mixed_name}')
        else:
            input_matrix = item_a.worldMatrix

        # blend matrices
        bm = self._create_node(MayaDgType.BLEND_MATRIX,
                               extra_part=f'blend_{i}_{mixed_name}_orient')
        pm.connectAttr(input_matrix, bm.inputMatrix)
        added_index = add_target_to_blend_matrix_node(bm)
        pm.connectAttr(item_b.worldMatrix, bm.target[added_index].targetMatrix)

        pm.connectAttr(bm.outputMatrix, item_c.offsetParentMatrix)

        blend_leader_attr = add_model_attribute(f'{item_c}',
                                                LimbAttribute.ORIENT_BLEND)
        pm.connectAttr(blend_leader_attr, bm.envelope)
        return blend_leader_attr

    def _blend_orients(self, item_a, item_b, item_c, i):
        """
        Get a mixed orientation of item_a and item_b, at item_b's position
        to drive item_c's xform attributes (translations, rotations, scales).
        Example usage: - use it on arm_2_skin to get a blended orient of
        arm_2_skin and arm_1_skin's orient. Can be used to blend elbows bend
        orientation.
        Args:
            item_a (pm.nt.Transform):
            item_b (pm.nt.Transform):
            item_c (pm.nt.Transform):
            i (int):

        Returns (pm.Attribute): blend leader attribute

        """
        return self._blend_matrices(item_a, item_b, item_c, i,
                                    orient_only=True)

    def _create_blend_skin_joints(self):
        """
        for each couple of skin_joints and its parent, create a new
        blend_joint placed like the skin_join that holds an attribute to
        switch between the skin_joint's and its parent's orientation.
        """
        skin_joints = self.limb.skin_joints
        parent = self._get_best_skin_joint_parent()
        for i, joint in enumerate(skin_joints):
            blend_joint = self._create_joint(
                    f'{str(i + 1)}_blend', parent=self.blend_skin_grp,
                    radius=joint.radius.get() * .95,
                    rotate_order=get_transform_rotate_order(str(joint)),
                    pymonk_type=LimbAttribute.BLEND_SKIN_JOINTS)
            blend_attr = self._blend_orients(parent, joint, blend_joint, i)
            parent = joint

    def _duplicate_guide_jnt_shape(self, guide_jnt, controller):
        shape_type = MayaShapeType.NURBS_CURVE.value
        source_shapes = guide_jnt.getShapes(type=shape_type)
        destination_shapes = controller.getShapes(type=shape_type)
        for i, source_shape in enumerate(source_shapes):
            if i >= len(destination_shapes):
                destination_shape = self._create_controller_shape(
                        controller)[0]
            else:
                destination_shape = destination_shapes[i]
            copy_curve_shape(source_shape, destination_shape)
            copy_color_settings(source_shape, destination_shape)
            new_index = destination_shape.overrideColor.get()

    def _get_best_anim_parent(self):
        first_controller_parent = self._get_first_anim_parent()
        parent = None
        if not self.limb.fk_anim_grp:
            parent = first_controller_parent
        if self.is_valid_left_handed:
            parent = self._create_left_handed_group('anim', parent=parent)

        return parent

    def _create_null_and_anim(self, index: int, guide_jnt: Joint,
                              shape_preset: ShapePreset=DEFAULT_FK_CONTROLLER,
                              parent=None):
        name = str(index + 1)
        kwargs = {'matrix': get_world_matrix(f'{guide_jnt}')}
        rotate_order = get_transform_rotate_order(str(guide_jnt))
        null = self._create_null(name, parent=parent,
                                 rotate_order=rotate_order, **kwargs)
        self.connect_multi(null, LimbAttribute.FK_ANIM_NULLS,
                           plug_name=LimbAttribute.LIMB_PART_LABEL)
        anim = self._create_anim(name, parent=null,
                                 parent_anim=parent, shape_preset=shape_preset,
                                 rotate_order=rotate_order, **kwargs)
        self._duplicate_guide_jnt_shape(guide_jnt, anim)

        # DIRTY FIX - TODO -> CLEAN
        pm.setAttr(null.s, 1, 1, 1)  # Avoid having -1 scales on null
        return anim

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        parent = self._get_best_anim_parent()
        for i, guide_jnt in enumerate(self.guide_joints):
            parent = self._create_null_and_anim(index=i, guide_jnt=guide_jnt,
                                                parent=parent)

    def _parent_children_skin_joints(self):
        """
        Automatically parent skin joints from children PymelLimbs in case of
        single limbs rebuild.
        """
        for child in get_children_limbs(self.limb):
            child_skin_joints = child.skin_joints
            if child_skin_joints:
                pm.parent(child_skin_joints[0], self.limb.skin_joints[-1])

    def _parent_children_controllers(self):
        """
        Automatically parent children PymelLimbs fk controllers in.
        """
        for child in get_children_limbs(self.limb):
            try:
                child_fk_controllers = child.fk_anims
                if child_fk_controllers:
                    pm.parent(child_fk_controllers[0],
                              get_best_fk_anim_parent(self.limb))
            except MissingLimbModelAttributeError:
                continue

    def _store_reset_attr_data(self):
        """
        Store reset attributes data
        :return:
        """
        kwargs = {'naming_convention': self.limb.naming_convention}
        for anim in self.limb.anims:
            store_reset_data_for_all_attributes(f'{anim}', **kwargs)

    def _parent_children_elements(self):
        self._parent_children_skin_joints()
        self._parent_children_controllers()
        self._store_reset_attr_data()

    def _auto_color_controllers(self):
        controllers = self.limb.anims
        if controllers:
            set_auto_color(controllers)

    def _post_build(self):
        """
        Display a success message.
        """
        LOGGER.info(f'Successfully ran {self}.')
        print('')

    def _get_decompose_matrix_node(self, transform: Transform):
        """
        Retrieves or creates a DecomposeMatrix node for the given transform.

        Args:
            transform (PyNode): The transform node for which the
            DecomposeMatrix node is needed.

        Returns:
            nt.DecomposeMatrix: If an existing DecomposeMatrix node is found,
                                it is returned.
                                If not, a new DecomposeMatrix node is created
                                and returned.

        Raises:
            MultipleConnectionsError: If multiple DecomposeMatrix nodes are
            found for the given transform.
        """
        node_type = MayaDgType.DECOMPOSE_MATRIX
        connections = pm.listConnections(transform.worldMatrix,
                                         type=node_type.value,
                                         d=True, s=False)
        print_list(connections, 'connections')
        if connections:
            if len(connections) > 1:
                raise MultipleConnectionsError(
                        f'Expected only one {node_type} node, got '
                        f'{len(connections)}: {connections}')
            return connections[0]
        else:
            world_position_dm = self._create_node(
                item_type=node_type,
                extra_part=f'{transform}_ws_pos')
            pm.connectAttr(transform.worldMatrix[0],
                           world_position_dm.inputMatrix)
            return world_position_dm

    def _get_mixed_matrix(self, dm_a, dm_b, extra_part: str=None):
        """
        use translate from item 'b' and rotate, scale from item 'a'.
        Args:
            dm_a:
            dm_b:
            extra_part:

        Returns:

        """
        if extra_part is None:
            extra_part = ''

        cm = self._create_node(MayaDgType.COMPOSE_MATRIX,
                               extra_part=f'mixed_{extra_part}')
        pm.connectAttr(dm_b.outputTranslate, cm.inputTranslate)
        pm.connectAttr(dm_a.outputRotate, cm.inputRotate)
        pm.connectAttr(dm_a.outputScale, cm.inputScale)
        return cm.outputMatrix

    def _connect_matrix_to_xforms(self,
                                  input_matrix: Attribute,
                                  transform: Transform,
                                  extra_part=None):
        """
        Args:
            input_matrix:
            transform:
            extra_part:

        Returns:

        """
        if extra_part is None:
            extra_part = ''

        dm_c = self._create_node(MayaDgType.DECOMPOSE_MATRIX,
                                 extra_part=extra_part)
        pm.connectAttr(input_matrix, dm_c.inputMatrix)
        pm.connectAttr(dm_c.outputTranslate, transform.translate)
        pm.connectAttr(dm_c.outputRotate, transform.rotate)
        pm.connectAttr(dm_c.outputScale, transform.scale)

    def _get_delta_vector(self, ws_pos_a_attr, ws_pos_b_attr):
        """
        Computes the delta vector between two world space positions.

        Args:
           ws_pos_a_attr (str): Attribute representing the first world space
                                position.
           ws_pos_b_attr (str): Attribute representing the second world space
                                position.

        Returns:
           pm.Attribute: The output attribute of a PlusMinusAverage node
                         representing the delta vector between the two world
                         space positions.
        """
        delta_pma = self._create_node(
            item_type=MayaDgType.PLUS_MINUS_AVERAGE,
            extra_part=f'{ws_pos_a_attr}_{ws_pos_b_attr}_delta')
        delta_pma.operation.set(2)

        # subtract world space position a vector, from ws position b
        pm.connectAttr(ws_pos_b_attr, delta_pma.input3D[0])
        pm.connectAttr(ws_pos_a_attr, delta_pma.input3D[1])
        return delta_pma.output3D

    def _scale_vector(self, delta_vector: Attribute, core_name: str,
                      scalar_factor: float=None, scale_attr=None):
        """
        Blend a delta vector with a given core vector using a Multiply/Divide
        node.

        Args:
            delta_vector (pm.Attribute): The input vector to be blended.
            core_name (str): The core vector's name used for naming
            conventions.
            scalar_factor (float, optional): The scalar factor for blending.
                                             Defaults to 0.5.
            scale_attr (pm.Attribute, optional): The vector attribute
                                                        for blending.
                                                        Defaults to None.

        Returns:
            str: The name of the output vector attribute from the
            Multiply/Divide  node.
        """
        if scalar_factor is None:
            scalar_factor = 0.5

        blend_md = self._create_node(item_type=MayaDgType.MULTIPLY_DIVIDE,
                                     extra_part=f'{core_name}_blend_vector')
        pm.connectAttr(delta_vector, blend_md.input1)
        if scale_attr:
            pm.connectAttr(scale_attr, blend_md.input2X)
            pm.connectAttr(scale_attr, blend_md.input2Y)
            pm.connectAttr(scale_attr, blend_md.input2Z)
        else:
            blend_md.input2.set(*(scalar_factor,) * 3)

        return blend_md.output

    def _get_offset_vector(self, vector_a, vector_b, core_name):
        """
        Calculate the offset vector between two input vectors.

        This function creates a PlusMinusAverage (PMA) node to calculate the
        offset vector between two input vectors (`vector_a` and `vector_b`).
        The result
        represents the difference between the world space positions of the
        vectors.

        Args:
            vector_a (str): The first input vector attribute.
            vector_b (str): The second input vector attribute.

        Returns:
            str: The name of the output 3D vector attribute representing the
            offset vector.

        Example:
            get_offset_vector('transformA.worldPosition',
                              'transformB.worldPosition', 'offsetAB')
            Returns the name of the output 3D vector attribute representing
            the offset between the world positions of transformA and
            transformB.
        """
        sum_pma = self._create_node(item_type=MayaDgType.PLUS_MINUS_AVERAGE,
                                    extra_part=f'{core_name}_origin_offset')
        sum_pma.operation.set(1)  # set to sum

        # subtract world space position a vector, from ws position b
        pm.connectAttr(vector_a, sum_pma.input3D[0])
        pm.connectAttr(vector_b, sum_pma.input3D[1])

        return sum_pma.output3D

    def _blend_positions(self, input_xform1, input_xform2, output_xform,
                         lerp_attr, lerp_value=0.5):
        """
        Perform linear interpolation (lerp) between the positions of two
        transforms and connects the resulting position into output_xform's
        position.

        This function allows the interpolation (in the range 0:1) between the
        world positions of two transforms (`input_xform1` & `input_xform2`)
        and drives the output_xform's position based on given lerp
        attr's value.

        Args:
            input_xform1 (PyNode): The first transform node.
            input_xform2 (PyNode): The second transform node.
            output_xform (PyNode): The output transform node.
            lerp_attr (pm.Attribute): linear interpolation attribute.
            lerp_value (float, optional): blend_value

        Returns:
            pm.Attribute: The linear interpolation (lerp) vector.

        Example:
            blend_positions(transform_a, transform_b, transform_c)
            # Returns an attribute representing the blended position of
            transform_a and transform_b.
        """

        LOGGER.info(f'_blend_positions: {input_xform1}, {input_xform2}, '
                    f'{output_xform}')

        # get world_pos_a
        transform_a_dm = self._get_decompose_matrix_node(input_xform1)
        ws_pos_a_attr = transform_a_dm.outputTranslate

        input1_name = input_xform1.nodeName(stripNamespace=True)
        input2_name = input_xform2.nodeName(stripNamespace=True)

        # get world pos b
        transform_b_dm = self._get_decompose_matrix_node(input_xform2)
        ws_pos_b_attr = transform_b_dm.outputTranslate

        delta_vector_attr = self._get_delta_vector(ws_pos_a_attr,
                                                   ws_pos_b_attr)
        lerp_attr = self._scale_vector(
            delta_vector_attr, core_name=f'{input1_name}_{input2_name}_lerp',
            scalar_factor=lerp_value, scale_attr=lerp_attr)
        output_position_attr = self._get_offset_vector(ws_pos_a_attr,
                                                       lerp_attr,
                                                       core_name=input1_name)
        pm.connectAttr(output_position_attr, output_xform.t)
        return lerp_attr

    def _get_add_double_attr(self, attr_1, attr_2, extra_part: str=None):
        add = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR,
                                extra_part=extra_part)
        for input_obj, mdl_input in ((attr_1, add.input1),
                                     (attr_2, add.input2)):
            if isinstance(input_obj, Attribute):
                pm.connectAttr(input_obj, mdl_input)
            else:
                mdl_input.set(input_obj)
        return add.output

    def _get_mult_double_attr(self,
                              attr_1: Union[float, int, Attribute],
                              attr_2: Union[float, int, Attribute],
                              extra_part: str=None) -> Attribute:
        """
        Create a multDoubleLinear node to get the result of a multiplication
        between given attributes attr_1 and attr_2 and return the output attr.
        Args:
            attr_1 (pm.nt.Attribute):
            attr_2 (pm.nt.Attribute):
            extra_part (str):

        Returns:
            (pm.nt.Attribute): multiplication result attribute
        """
        mdl = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                extra_part=extra_part)
        for input_obj, mdl_input in ((attr_1, mdl.input1),
                                     (attr_2, mdl.input2)):
            if isinstance(input_obj, Attribute):
                pm.connectAttr(input_obj, mdl_input)
            else:
                mdl_input.set(input_obj)
        return mdl.output

    def _get_mult_double3_attr(self, attr_1, attr_2, extra_part='',
                               node=False):
        """
        Create a multiplyDivide node to get the result of a multiplication
        between given attributes attr_1 and attr_2 and return the output attr.
        Args:
            attr_1 (pm.nt.Attribute):
            attr_2 (pm.nt.Attribute):
            extra_part (str):

        Returns:
            (pm.nt.Attribute): multiplication result attribute
        """
        md = self._create_node(MayaDgType.MULTIPLY_DIVIDE,
                               extra_part=extra_part)
        for input_obj, md_input in ((attr_1, md.input1),
                                     (attr_2, md.input2)):
            if isinstance(input_obj, Attribute):
                pm.connectAttr(input_obj, md_input)
            else:
                md_input.set(input_obj)
        if node:
            return md
        return md.output

    def _get_blended_double_attr(self, attr_1=None, attr_2=None, blender=None,
                                 extra_part=''):
        """
        Create a multDoubleLinear node to get the result of a multiplication
        between given attributes attr_1 and attr_2 and return the output attr.
        Args:
            attr_1 (pm.nt.Attribute):
            attr_2 (pm.nt.Attribute):
            extra_part (str):

        Returns:
            (pm.nt.Attribute): multiplication result attribute
        """
        blend_colors = self._create_node(MayaDgType.BLEND_COLORS,
                                         extra_part=extra_part)
        for src, dest in ((attr_1, blend_colors.color1R),
                          (attr_2, blend_colors.color2R),
                          (blender, blend_colors.blender)):
            if src:
                if isinstance(src, Attribute):
                    pm.connectAttr(src, dest)
                else:
                    dest.set(src)
        return blend_colors.outputR

    def _get_blended_double3_attr(self, item_a, item_b, attr, blender=0,
                                  extra_part=''):
        """

        Args:
            item_a (pm.nt.Transform, pm.nt.Joint):
            item_b (pm.nt.Transform, pm.nt.Joint):
            attr (str):
            blender (float, int, Attribute):
            extra_part (str):

        Returns (Attribute): blended value double3 attributes

        """
        blend = self._create_node(MayaDgType.BLEND_COLORS,
                                  extra_part=extra_part)
        pm.connectAttr(f'{item_a}.{attr}', blend.color1)
        pm.connectAttr(f'{item_b}.{attr}', blend.color2)
        if isinstance(blender, Attribute):
            pm.connectAttr(blender, blend.blender)
        else:
            blend.blender.set(blender)
        return blend.output

    def _limit_non_twist_rotations(self):
        """
        Set given parent's bend_extreme_anim_nulls rotation limits, except for
        the aim_axis.
        """
        settings = []
        abs_aim_vector = self.abs_aim_vector
        for axis in AXES_VEC:
            if tuple(abs_aim_vector) == tuple(axis):
                # do not limit the aim_axis rotation to allow twist
                value = ()
            else:
                value = (0, 0)
            settings.append(value)

        set_limits(self.parent.bend_extreme_anim_nulls[-1], 'r', settings)

    def _constrain_parent_last_bend_extreme_anim_null(self):
        """
        Constrain last bend extreme anim null with first hand skin joint.
        Mostly to perform twist rotation.
        """
        bend_extreme_anim_nulls = self.parent.bend_extreme_anim_nulls
        if not bend_extreme_anim_nulls:
            raise MissingBendExtremeAnimNullError(
                    f'Expected parent bend extreme anim nulls, got: '
                    f'{bend_extreme_anim_nulls}')
        last_parent_bend_extreme_anim_null = bend_extreme_anim_nulls[-1]
        # pm.connectAttr(self.skin_joints[0].ry,
        #                self.parent.bend_extreme_anim_nulls[-1].ry)
        pm.parentConstraint(self.limb.skin_joints[0],
                            last_parent_bend_extreme_anim_null, mo=True)

    def _create_children_anims_anchor(self):
        """
        Create a null that follows the last skin joint, so that controllers
        can parent to it and follow the limbs, whether it's in Ik or Fk mode.
        Better to use on limbs without ik-fk switch, but with ik-fk parent.
        """
        source_joint = self.anim_anchor_source_joint
        source_joint_str = str(source_joint)

        children_anims_anchor = self._create_null(
                LimbAttribute.CHILDREN_ANIMS_ANCHOR,
                parent=self.root.last_root_controller,
                matrix=get_world_matrix(source_joint_str),
                rotate_order=get_transform_rotate_order(source_joint_str))
        self.connect_single(children_anims_anchor,
                            LimbAttribute.CHILDREN_ANIMS_ANCHOR)
        pm.parentConstraint(source_joint, self.children_anims_anchor)
        pm.connectAttr(source_joint.s, self.children_anims_anchor.s)

    def _get_length_attr(self, start_transform, end_transform, extra_part=''):
        """
        Create a distance between node from start_transform to end_transform
        and return the new distance attribute.
        Args:
            start_transform (pm.nt.Transform): transform to start getting
                                               distance from.
            end_transform (pm.nt.Transform): transform to end getting distance
                                            from.
            extra_part (str): increment suffix

        Returns (pm.Attribute): distance attribute that dynamically expresses
                                the distance between start_transform and
                                end_transform.
        """
        distance_node = self._create_node(MayaDgType.DISTANCE_BETWEEN,
                                          extra_part=extra_part)
        pm.connectAttr(start_transform.worldMatrix[0], distance_node.inMatrix1)
        pm.connectAttr(end_transform.worldMatrix[0], distance_node.inMatrix2)
        return distance_node.distance

    def _get_quotient_attr(self, dividend: str, divisor: str,
                           extra_part: str=None) -> str:
        """
        Create a multiplyDivide node to divide dividend by divisor and
        return quotient attribute.
        Args:
            dividend: numeric attribute name
            divisor: numeric attribute name
            extra_part: optional name part

        Returns:
            Quotient attribute name
        """
        md = self._create_node(MayaDgType.MULTIPLY_DIVIDE,
                               extra_part=extra_part)
        cmds.setAttr(f'{md}.operation', 2)  # set to divide mode
        cmds.connectAttr(dividend, f'{md}.input1X')
        cmds.connectAttr(divisor, f'{md}.input2X')
        return f'{md}.outputX'

    def _get_stretch_ratio_attr(self, length_attr: Attribute,
                                default_length_attr: Attribute,
                                extra_part: str=None) -> Attribute:
        """
        Creates nodes to divide given length_attr's value, by given
        total_length value and return the resulting value attribute.
        Args:
            length_attr: length attribute (e.g.: shoulder to elbow, elbow to
            wrist, hip to knee, etc...)
            default_length_attr: default length when not squashed or stretched.
            extra_part:

        Returns:
            new stretch_ratio attribute
        """
        if extra_part is None:
            extra_part = ''

        md = self._create_node(MayaDgType.MULTIPLY_DIVIDE,
                               extra_part=extra_part)
        md.operation.set(2)  # set to divide mode
        pm.connectAttr(length_attr, md.input1X)
        pm.connectAttr(default_length_attr, md.input2X)
        return md.outputX

    def _get_mass_conservation_attr(self, stretch_ratio_attr):
        """
        Return an attribute that allows mass conservation when used in
        combination with input stretch_ratio_attr.
        output = 1/input^0.5
        Args:
            stretch_ratio_attr:

        Returns:

        """
        inv_sqrt_md = self._create_node(MayaDgType.MULTIPLY_DIVIDE,
                                        extra_part='inv_sqrt')
        inv_sqrt_md.operation.set(3)
        inv_sqrt_md.input2X.set(-0.5)
        pm.connectAttr(stretch_ratio_attr, inv_sqrt_md.input1X)
        return inv_sqrt_md.outputX

    def _get_global_scaled_length_attr(self, default_length_attr: Attribute,
                                       global_scale_attr: Attribute):
        """

        Args:
            default_length_attr (Attribute):
            global_scale_attr (Attribute):

        Returns (Attribute): multiplied attribute

        """
        mdl = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                extra_part='global_scaled_length')
        pm.connectAttr(default_length_attr, mdl.input1)
        pm.connectAttr(global_scale_attr, mdl.input2)
        return mdl.output

    def _get_optional_mass_comp_attr(self, mass_comp_system_attr):
        """
        Args:
            mass_comp_system_attr: attribute that always holds the
            system's mass compensation value.

        Returns:
            resulting attribute that is equal to:
                if mass_comp_anim == 0: Default Value (1.0).
                if mass_comp_anim == 1: mass_comp_system.

        """
        default_value = 1.0
        blend_colors = self._create_node(MayaDgType.BLEND_COLORS,
                                         extra_part='mass_comp')
        pm.connectAttr(mass_comp_system_attr, blend_colors.color1R)
        # pm.connectAttr(, bend_colors.color2R)
        blend_colors.color2R.set(default_value)
        pm.connectAttr(self.limb.mass_comp_amount_attr, blend_colors.blender)
        self.connect_single(blend_colors,
                            LimbAttribute.OPTIONAL_MASS_COMP_NODE)
        return blend_colors.outputR

    def _get_optional_stretch_ratio_attr(self, stretch_ratio_system_attr,
                                         blender=0.0):
        """
        :param stretch_ratio_system_attr: attribute that always holds the value
        of stretch ratio of the system.
        :return: resulting attribute that is equal to:
        - Default Value (1.0) if stretch_ratio_anim == 0.
        - stretch_ratio_system if stretch_ratio_anim == 1.
        """
        default_stretch_value = 1.0
        blend_colors = self._create_node(MayaDgType.BLEND_COLORS,
                                         extra_part='stretch_ratio')
        pm.connectAttr(stretch_ratio_system_attr, blend_colors.color1R)
        # pm.connectAttr(, bend_colors.color2R)
        blend_colors.color2R.set(default_stretch_value)

        # pm.connectAttr(self.limb_stretch_amount_attr, blend_colors.blender)
        # Force stretch to 1 since bend doesn't work that well without it.
        if type(blender) is Attribute:
            pm.connectAttr(blender, blend_colors.blender)
        else:
            blend_colors.blender.set(blender)

        return blend_colors.outputR

    def _create_fk_anim_connected_nulls(self):
        fk_anim_nulls = self.limb.fk_anim_nulls
        fk_anims = self.limb.fk_anims

        fk_anim_nulls_amount = len(fk_anim_nulls)
        fk_anims_amount = len(fk_anims)
        assert fk_anim_nulls_amount == fk_anims_amount, (
            f'Expected as many fk_anim_nulls as fk_anims, got: '
            f'{fk_anim_nulls_amount}, {fk_anims_amount}.')
        for i, (fk_anim_null, fk_anim) in enumerate(zip(fk_anim_nulls,
                                                        fk_anims)):
            fk_anim_parent = fk_anim.getParent()
            assert fk_anim_parent == fk_anim_null, (
                f'Expected that fk_anim {fk_anim}\'s parent be fk_anim null: '
                f'{fk_anim_null}, got: {fk_anim_parent}.')
            kwargs = {'matrix': get_world_matrix(str(fk_anim)),
                      'parent': fk_anim_null}

            name = f'{i + 1}_fk_chain_connected_anim'
            fk_chain_connected_anim_null = self._create_null(name, **kwargs)
            self.connect_multi(fk_chain_connected_anim_null,
                               LimbAttribute.FK_CHAIN_CONNECTED_ANIM_NULLS,
                               plug_name=LimbAttribute.LIMB_PART_LABEL)
            fk_anim.setParent(fk_chain_connected_anim_null)

    def _get_remap_attr(self, input_attr,
                        in_min: float, in_max: float,
                        out_min: float, out_max: float,
                        extra_part: str) -> Attribute:
        blend_rv = self._create_node(MayaDgType.REMAP_VALUE,
                                     extra_part=extra_part)
        pm.connectAttr(input_attr, blend_rv.inputValue)
        blend_rv.inputMin.set(in_min)
        blend_rv.inputMax.set(in_max)
        blend_rv.outputMin.set(out_min)
        blend_rv.outputMax.set(out_max)
        return blend_rv.outValue

    def _add_skin_proxy_on_joints(self, joints_list):
        """Add Skin Proxy on given joints."""
        if not len(joints_list) > 1:
            raise ValueError(f'Expected at least 2 joints, got: '
                             f'{joints_list}.')
        self.skin_proxy_builder.items = joints_list
        self.skin_proxy_builder.name = self.limb.unique_label
        self.skin_proxy_builder.build()
    # endregion
