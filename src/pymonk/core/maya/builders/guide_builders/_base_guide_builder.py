from typing import Union, Tuple, cast, Optional, List

import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

from smks_core.src.logging import LOGGER
from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.xforms.cmds import get_world_position

from smks_core.src.maya.nodes.xforms.local_rotation_axes import show_local_axes
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.rigging.curve_tools import add_shape_scale_factor_attribute

from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.nodes.xforms.pymel import (check_item_matrix,
                                                   get_local_normalized_vector,
                                                   get_distance_between_items)
from smks_core.src.pymonk.core.exceptions.limbs.guides import (TipGuideError,
                                                               UpGuideError)
from smks_core.src.pymonk.core.exceptions.limbs.limb import NoMirrorLimbError
from smks_core.src.pymonk.core.maya.builders.builder_tools import (get_limb_guides)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_checks import (
    check_guides_amount, check_guides_order)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_xforms import (
    get_mirror_guides_xforms, get_default_split_position)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.guide_memories import (
    get_guide_memory)

from smks_core.src.pymonk.core.maya.builders.guide_builders._maya_guide_builder import _MayaGuideBuilder
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.pymonk.core.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.exceptions.limb_models import MirrorLimbModelError


from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.guide_joint_shapes import mirror_custom_shapes, mirror_guide_joints
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.three_sided_guides import (
    get_three_sided_limb_mirror_guides,
    get_three_sided_limb_mirror_guide_joints)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.maths.vectors.data_formats import Vector3


class _BaseGuideBuilder(_MayaGuideBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.GUIDE_SYSTEM_NODES)

    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_FK_CONTROLLER

    @property
    def length(self):
        return self.limb.length

    @property
    def direction(self):
        return self.limb.direction

    @property
    def up_direction(self):
        return self.limb.up_direction

    def _get_default_split_position(self, i,
                                    splits: int) -> Tuple[float,float, float]:
        """
        Calculate split position base on guide index, splits amount on the
        limbs, limbs direction, limbs up direction and base limbs position.
        Args:
            i:
            splits:

        Returns:
            split 3d position
        """
        base_pos_ = self.base_position

        limb = self.limb
        l = limb.length
        dir_ = limb.direction
        up_dir_ = limb.up_direction

        split_position = [(d * l * (i + 1) / splits) + b + (u * .02 * l)
                          for d, u, b in zip(dir_, up_dir_, base_pos_)]
        return cast(Tuple[float, float, float], split_position)

    def _get_split_position(
            self, i: int, splits_amount: int,
            guide_memory: Union[Transform, Joint]=None) \
            -> Tuple[float, float, float]:
        """
        Get split guide position either from optional guide_memory's world
        position, or based on the split guide index and the amount of splits in
        the limbs.
        Args:
            i: split index
            splits_amount: amount of splits in the limbs
            guide_memory: optional maya transform node

        Returns:
            3d vector
        """
        if guide_memory:
            # return pm.xform(guide_memory, q=True, ws=True, t=True)
            return get_world_position(f'{guide_memory}')
        else:
            return get_default_split_position(self.base_position,
                                              self.length,
                                              self.direction,
                                              self.up_direction,
                                              i,
                                              splits_amount)

    def _get_parent_limb_guide_joint(
            self) -> Optional[Union[Transform, Joint]]:
        """
        Returns:
            best parent's guide_joint, usually, last_guide_joint
        """
        if not self.parent:
            return None
        if self.parent.is_root:
            if self.left_handed:
                return self.root.left_handed_guide_joints_grp
            else:
                return self.root.guide_joints_grp
        else:
            return self.parent.last_guide_joint

    def _create_guide_joints(self):
        LOGGER.info('Create guide_joints...')
        guides = self.limb.split_guides
        guides.insert(0, self.limb.base_guide)
        LOGGER.debug(f'Creating joints for guides: {guides}')
        for i, guide in enumerate(guides):
            LOGGER.debug(f'{guide}')
            if i:
                parent = self.limb.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint = self._create_guide_joint(i, parent=parent)
            joint.radius.set(self.limb.radius)
            show_local_axes(joint)
            pm.pointConstraint(guide, joint)

            # orient guide_joint
            sign = -1 if guide == self.limb.tip_guide else 1
            pm.aimConstraint(
                    self.limb.guides[i + sign], joint,
                    aimVector=[sign * _ for _ in self.limb.aim_vector],
                    upVector=self.limb.up_vector, worldUpType='object',
                    worldUpObject=self.limb.up_guide)
            joint.t.set(lock=True)
            joint.r.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(lock=True)

    def _create_guide_controllers(self):
        LOGGER.info('Creating guide_controllers...')
        for i, guide_joint in enumerate(self.limb.guide_joints):
            size = guide_joint.radius.get() * PymonkEnum.CONTROLLER_SCALE_RATIO
            shapes = self._create_joint_shape(joint=guide_joint,
                                              shape_preset=self.shape_preset,
                                              color=self.limb.color)
            for j, shape in enumerate(shapes):
                if self.shape_preset is ShapePreset.CIRCLE:
                    LOGGER.info(f'self.core_name: {self.naming.core_name}')
                    make_circle_node = self._create_node(
                        MayaDgType.MAKE_NURB_CIRCLE,
                        extra_part=f'{i + 1}_jntSha{j}',
                        pymonk_type=LimbAttribute.GUIDE_SYSTEM_NODES)
                    LOGGER.info(f'make_circle_node: {make_circle_node}')
                    pm.connectAttr(make_circle_node.outputCurve, shape.create)
                    pm.connectAttr(guide_joint.radius, make_circle_node.radius)
                    pm.connectAttr(self.limb.aim_vector_attr,
                                   make_circle_node.normal)
                    if not i:
                        self.connect_attr(make_circle_node.radius,
                                          self.limb.radius_attr)
                else:
                    scale_factor_attribute = add_shape_scale_factor_attribute(
                        shape)
                    for axis in pm.listAttr(scale_factor_attribute)[1:]:
                        pm.connectAttr(
                                guide_joint.radius,
                                f'{scale_factor_attribute.node()}.{axis}')
                # set_color(shape, self.color)

    def _check_mirror_limb_model(self, mirror_limb: MayaLimb):
        """
        Args:
            mirror_limb:

        Raises:
            MirrorLimbModelError: if mirror_limb and self.Limb have the same
            MayaLimbModel.
        """
        limb_model = self.limb.model
        mirror_limb_model = mirror_limb.model
        if mirror_limb_model == limb_model:
            raise MirrorLimbModelError(
                    f'Expected a mirror_limb.model different from self.model '
                    f'({limb_model}), got: {mirror_limb_model}.')

    def _mirror_limb_is_valid(self, mirror_limb: MayaLimb) -> bool:
        self._check_mirror_limb_model(mirror_limb)
        return mirror_limb.auto_mirror

    def _get_three_sided_limb_mirror_guides(self, from_side):
        guides_to_mirror = self._get_guides_to_mirror(from_side)
        return get_three_sided_limb_mirror_guides(guides_to_mirror, from_side,
                                                  self.naming_convention)

    def _get_three_sided_limb_mirror_guide_joints(self, from_side):
        guide_joints_to_mirror = self.limb.get_guide_joints_from_side(
                from_side)
        return get_three_sided_limb_mirror_guide_joints(
                guide_joints_to_mirror, from_side, self.naming_convention)

    def _get_three_sided_limb_mirror_guides_and_joints(
            self,
            from_side: SideName) -> Tuple[List[Transform], List[Transform]]:
        """For three sided limbs only."""
        mirror_guides = self._get_three_sided_limb_mirror_guides(from_side)
        _mirror_guide_joints = self._get_three_sided_limb_mirror_guide_joints(
                from_side)
        return mirror_guides, _mirror_guide_joints

    def _get_single_sided_limb_mirror_guides_and_joints(
            self) -> Tuple[List[Transform], List[Transform]]:
        mirror_limb = self.mirror_limb
        LOGGER.info(f'    mirror_limb: {mirror_limb}')
        if not self._mirror_limb_is_valid(mirror_limb):
            raise NoMirrorLimbError(f'mirror_limb: {mirror_limb} is not valid '
                                    f'for mirror and will be skipped.')
        mirror_guides = get_limb_guides(mirror_limb)
        _mirror_guide_joints = mirror_limb.guide_joints
        return mirror_guides, _mirror_guide_joints

    def _get_mirror_guide_tuple(self, from_side):
        if self.limb.is_three_sided:
            return self._get_three_sided_limb_mirror_guides_and_joints(
                    from_side)
        else:
            return self._get_single_sided_limb_mirror_guides_and_joints()

    def _get_guides_to_mirror(self, from_side):
        if self.limb.is_three_sided:
            return self.limb.get_guides_from_side(from_side)
        else:
            return self.limb.get_guides_for_placement()

    def _get_guide_joins_to_mirror(self, from_side):
        if self.limb.is_three_sided:
            return self.limb.get_guide_joints_from_side(from_side)
        else:
            return self.limb.guide_joints

    def mirror(self,
               from_side: SideName.LEFT,
               mirror_vector: Vector3=MIRROR_VECTOR,
               custom_shapes: bool=False):
        """
        Mirror guides based on given mirror_limb
        Args:
            from_side:
            mirror_vector:
            custom_shapes:

        Returns:

        """
        limb = self.limb

        if not self.limb.is_valid_for_mirror(from_side):
            return

        guides = get_limb_guides(limb)
        if not guides:
            return

        LOGGER.info(f'Mirroring {limb}...')

        mirror_guides, _mirror_guide_joints = self._get_mirror_guide_tuple(
                from_side)

        guides_to_mirror = self._get_guides_to_mirror(from_side)
        LOGGER.info(f'guides_to_mirror: {guides_to_mirror}')
        LOGGER.info(f'mirror_guides: {mirror_guides}')
        check_guides_amount(guides_to_mirror, mirror_guides)
        check_guides_order(guides_to_mirror, mirror_guides)
        get_mirror_guides_xforms(guides_to_mirror, mirror_guides,
                                 mirror_vector=mirror_vector)

        guide_joints_to_mirror = self._get_guide_joins_to_mirror(from_side)
        mirror_guide_joints(guide_joints_to_mirror, _mirror_guide_joints)
        if custom_shapes:
            mirror_custom_shapes(guide_joints_to_mirror,
                                 _mirror_guide_joints)

    def _delete_memory_locators(self):
        guides_memory = self.limb.guides_memory
        LOGGER.info(f'Deleting {len(guides_memory)} guides_memory...')
        pm.delete(guides_memory)

    def store_split_guides_matrices(self):
        self._delete_memory_locators()
        split_guides = self.limb.split_guides
        split_guide_joints = self.limb.split_guide_joints
        LOGGER.info(f'split_guides: {split_guides}')
        LOGGER.info(f'split_guide_joints: {split_guide_joints}')
        LOGGER.info(f'Storing matrices from {len(split_guides)} split_guides '
                    f'...')
        for i, (guide, guide_joint) in enumerate(zip(split_guides,
                                                     split_guide_joints)):
            LOGGER.info(f'guide: {guide}')
            matrix = pm.xform(guide, q=True, ws=True, m=True)
            LOGGER.info(f'matrix: {matrix}')
            memory_locator = self._create_locator(
                    f'guide_{i + 2}_memory',
                    parent=self.root.guide_helpers_grp,
                    pymonk_type=LimbAttribute.GUIDES_MEMORY)
            pm.xform(memory_locator, ws=True, matrix=matrix)
            radius = guide_joint.radius.get()
            for shape in memory_locator.getShapes():
                shape.localScale.set(*[radius, ] * 3)

    def _create_and_constrain_guides_and_guide_joints(self):
        """
        Create the limbs guides, constraint pymel_limbs with root_guide,
        create_guide_joints and guide_controllers .
        """
        self._create_guides()
        self._constrain_limb_model()
        self._create_guide_joints()
        self._create_guide_controllers()

    def _restore_guides_position(self):
        splits = self.limb.split_guides
        split_joints = self.limb.split_guide_joints

        if len(self.limb.guides) > 1:

            splits_amount = len(splits) + 1
            guides_memory = self.limb.guides_memory

            for i, (split_guide, split_joint) in enumerate(zip(splits,
                                                               split_joints)):
                split_guide.radius.set(0.75)

                guide_memory = get_guide_memory(guides_memory, i)
                split_position = self._get_split_position(i, splits_amount,
                                                          guide_memory)

                pm.xform(split_guide, ws=True, t=split_position)
                if guide_memory:
                    guide_memory_shape = guide_memory.getShape()
                    scale_x = guide_memory_shape.localScaleX.get()
                    split_joint.radius.set(scale_x)

    def build(self):
        self._check_existing_guides()
        self._create_and_constrain_guides_and_guide_joints()
        if not len(self.limb.guides) > 1:
            return
        self._create_guide_curve()

    def store_limb_directions(self):
        """
        Calculate current direction and up_direction normalized vectors and
        store them in their respective PymelLimb attributes
        """
        base_guide = self.limb.base_guide

        try:
            tip_guide = self.limb.tip_guide
        except TipGuideError:
            tip_guide = None

        try:
            up_guide = self.limb.up_guide
        except UpGuideError:
            up_guide = None

        if up_guide:
            try:
                self.limb.attribute.up_direction = (
                    get_local_normalized_vector(base_guide, up_guide))
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

        if tip_guide:
            try:
                self.limb.attribute.direction = get_local_normalized_vector(
                        base_guide, tip_guide)
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

            self.limb.attribute.length = get_distance_between_items(
                    base_guide, tip_guide)
        
    # def delete(self):
    #     if not self.guides:
    #         raise NoGuidesError(f'{self} does not have any guide to delete.')
    #     super().delete()

    def restore_matrix(self, matrix):
        model = self.limb.model
        # matrix restore
        pm.xform(model, ws=True, m=matrix)

        # TODO : to remove later (optimize)
        check_item_matrix(model, matrix)
