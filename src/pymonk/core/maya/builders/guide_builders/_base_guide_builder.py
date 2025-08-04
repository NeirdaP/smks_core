# Standard Libraries
from typing import Union, Tuple, cast, Optional, List

# Pymel
import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

# Core
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.linguistics.naming_conventions.sides import SideName

# Core - Maya - Maths
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.python.maths.vectors.data_formats import Vector3

# Core - Maya - Nodes
from smks_core.src.maya.nodes.xforms.cmds import get_world_position
from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.maya.nodes.xforms.local_rotation_axes import show_local_axes
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.pymel import (check_item_matrix,
                                                   get_local_normalized_vector,
                                                   get_distance_between_items)

# Core - Maya - Rigging
from smks_core.src.maya.rigging.curve_tools import (
    add_shape_scale_factor_attribute)

# Pymonk - Core
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions.limbs.guides import (TipGuideError,
                                                               UpGuideError)
from smks_core.src.pymonk.core.exceptions.limbs.limb import NoMirrorLimbError

# Pymonk - Core - Maya
from smks_core.src.pymonk.core.maya.builders.exceptions import (
    MirrorLimbSkipError)
from smks_core.src.pymonk.core.maya.builders.utils import get_limb_guides
from smks_core.src.pymonk.core.maya.builders.guide_builders.\
    _maya_guide_builder import _MayaGuideBuilder

# Pymonk - Core - Maya - Limb
from smks_core.src.pymonk.core.maya.limb_mirror_tools import (
    mirror_limb_is_valid)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)

# Pymonk - Core - Maya - Limb Part Tools
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.get import (
    get_best_guide_joints_parent)
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.set import (
    reset_left_handed_joint, lock_joint_xforms)
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.\
    guide_joint_shapes import mirror_custom_shapes, mirror_guide_joints

from smks_core.src.pymonk.core.maya.limb_part_tools.guides.checks import (
    check_guides_amount, check_guides_order)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.memories import (
    get_guide_memory)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.three_sided import (
    get_three_sided_limb_mirror_guides,
    get_three_sided_limb_mirror_guide_joints)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.xforms import (
    mirror_guides_xforms, get_default_split_position)


class _BaseGuideBuilder(_MayaGuideBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.GUIDE_SYSTEM_NODES)

    # region Properties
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

    @property
    def rotate_order(self) -> RotateOrder:
        return RotateOrder.XZY
    # endregion

    # region Public Methods
    def build(self):
        LOGGER.info(f'Building : {self} {self.limb}')
        try:
            self._check_existing_guides()
            self._create_and_constrain_guides_and_guide_joints()
            if not len(self.limb.guides) > 1:
                return
            self._create_guide_curve()
        except Exception as e:
            LOGGER.error(f'Something went wrong during {self.limb} guide '
                         f'building: {e}')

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
        try:
            mirror_guides, _mirror_guide_joints = self._get_mirror_guide_tuple(
                    from_side)
        except MirrorLimbSkipError as e:
            LOGGER.warning(str(e))
            return

        guides_to_mirror = self._get_guides_to_mirror(from_side)
        # LOGGER.info(f'guides_to_mirror: {guides_to_mirror}')
        # LOGGER.info(f'mirror_guides: {mirror_guides}')
        check_guides_amount(guides_to_mirror, mirror_guides)
        check_guides_order(guides_to_mirror, mirror_guides)
        if self.limb.left_handed:
            # copy_guides_xforms(guides_to_mirror, mirror_guides)
            mirror_guides_xforms(guides_to_mirror, mirror_guides,
                                 mirror_vector=mirror_vector)
        else:
            mirror_guides_xforms(guides_to_mirror, mirror_guides,
                                 mirror_vector=mirror_vector)



        guide_joints_to_mirror = self._get_guide_joins_to_mirror(from_side)
        mirror_guide_joints(guide_joints_to_mirror, _mirror_guide_joints)
        if custom_shapes:
            mirror_custom_shapes(guide_joints_to_mirror,
                                 _mirror_guide_joints)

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

    def restore_matrix(self, matrix):
        model = self.limb.model
        # matrix restore
        pm.xform(model, ws=True, m=matrix)

        # TODO : to remove later (optimize)
        check_item_matrix(model, matrix)
    # endregion

    # region Private Methods
    def _delete_memory_locators(self):
        guides_memory = self.limb.guides_memory
        LOGGER.info(f'Deleting {len(guides_memory)} guides_memory...')
        pm.delete(guides_memory)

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

            for i, (split_guide, split_joint) in enumerate(
                    zip(splits, split_joints)):
                split_guide.radius.set(0.75)

                guide_memory = get_guide_memory(guides_memory, i)
                split_position = self._get_split_position(i, splits_amount,
                                                          guide_memory)

                pm.xform(split_guide, ws=True, t=split_position)
                if guide_memory:
                    guide_memory_shape = guide_memory.getShape()
                    scale_x = guide_memory_shape.localScaleX.get()
                    split_joint.radius.set(scale_x)

    def _get_default_split_position(self, i, splits: int) -> \
            Tuple[float, float, float]:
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

        split_position = [
            (d * l * (i + 1) / splits) + b + (u * .02 * l) for
            d, u, b in zip(dir_, up_dir_, base_pos_)]
        return cast(Tuple[float, float, float], split_position)

    def _get_split_position(self, i: int, splits_amount: int,
            guide_memory: Union[Transform, Joint] = None) -> \
    Tuple[float, float, float]:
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
            return get_default_split_position(
                self.base_position, self.length,
                self.direction, self.up_direction, i,
                splits_amount)

    def _get_parent_limb_guide_joint(self) -> Optional[
        Union[Transform, Joint]]:
        """
        Returns:
            best parent's guide_joint, usually, last_guide_joint
        """
        return get_best_guide_joints_parent(self.limb,
                                            self.parent,
                                            self.root)

    def _create_guide_joints(self):
        LOGGER.info('Create guide_joints...')
        guides = self.limb.split_guides
        guides.insert(0, self.limb.base_guide)
        LOGGER.debug(f'Creating joints for guides: {guides}')
        parent = self._get_parent_limb_guide_joint()
        for i, guide in enumerate(guides):
            LOGGER.debug(f'{guide}')
            if i:
                parent = self.limb.guide_joints[-1]

            pm.select(parent, replace=True)
            joint = self._create_guide_joint(i, parent=parent,
                                             rotate_order=self.rotate_order)
            joint.radius.set(self.limb.radius)
            show_local_axes(joint)
            pm.pointConstraint(guide, joint)

            # orient guide_joint
            sign = -1 if guide == self.limb.tip_guide else 1
            pm.aimConstraint(self.limb.guides[i + sign], joint,
                    aimVector=[sign * _ for _ in
                               self.limb.aim_vector],
                    upVector=self.limb.up_vector,
                    worldUpType='object',
                    worldUpObject=self.limb.up_guide)

            if self.is_valid_left_handed:
                reset_left_handed_joint(joint)
            lock_joint_xforms(joint)

    def _create_guide_controllers(self):
        LOGGER.info('Creating guide_controllers...')
        for i, guide_joint in enumerate(
                self.limb.guide_joints):
            size = guide_joint.radius.get() * PymonkEnum.CONTROLLER_SCALE_RATIO
            shapes = self._create_joint_shape(
                joint=guide_joint,
                shape_preset=self.shape_preset,
                color=self.limb.color)
            for j, shape in enumerate(shapes):
                if self.shape_preset is ShapePreset.CIRCLE:
                    LOGGER.info(
                        f'self.core_name: {self.naming.core_name}')
                    make_circle_node = self._create_node(
                            MayaDgType.MAKE_NURB_CIRCLE,
                            extra_part=f'{i + 1}_jntSha{j}',
                            pymonk_type=LimbAttribute.GUIDE_SYSTEM_NODES)
                    LOGGER.info(
                        f'make_circle_node: {make_circle_node}')
                    pm.connectAttr(
                        make_circle_node.outputCurve,
                        shape.create)
                    pm.connectAttr(guide_joint.radius,
                                   make_circle_node.radius)
                    pm.connectAttr(self.limb.aim_vector_attr,
                                   make_circle_node.normal)
                    if not i:
                        self.connect_attr(
                            make_circle_node.radius,
                            self.limb.radius_attr)
                else:
                    scale_factor_attribute = add_shape_scale_factor_attribute(
                            shape)
                    for axis in pm.listAttr(
                            scale_factor_attribute)[1:]:
                        pm.connectAttr(guide_joint.radius,
                                f'{scale_factor_attribute.node()}.{axis}')
                        # set_color(shape, self.color)

    def _get_three_sided_limb_mirror_guides(self, from_side):
        guides_to_mirror = self._get_guides_to_mirror(from_side)
        return get_three_sided_limb_mirror_guides(guides_to_mirror, from_side,
                                                  self.naming_convention)

    def _get_three_sided_limb_mirror_guide_joints(self, from_side):
        guide_joints_to_mirror = self.limb.get_guide_joints_from_side(
                from_side)
        return get_three_sided_limb_mirror_guide_joints(guide_joints_to_mirror,
                                                        from_side,
                                                        self.naming_convention)

    def _get_three_sided_limb_mirror_guides_and_joints(self,
                                                       from_side: SideName)\
            -> Tuple[List[Transform], List[Transform]]:
        """For three sided limbs only."""
        mirror_guides = self._get_three_sided_limb_mirror_guides(from_side)
        _mirror_guide_joints = self._get_three_sided_limb_mirror_guide_joints(
                from_side)
        return mirror_guides, _mirror_guide_joints

    def _get_single_sided_limb_mirror_guides_and_joints(
            self) -> Tuple[List[Transform], List[Transform]]:
        limb = self.limb
        mirror_limb = self.mirror_limb
        LOGGER.info(f'    mirror_limb: {mirror_limb}')
        if mirror_limb is None:
            raise MirrorLimbSkipError('No valid mirror limb could be found '
                                      f'for {limb}')

        if not mirror_limb_is_valid(limb, mirror_limb):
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
    # endregion