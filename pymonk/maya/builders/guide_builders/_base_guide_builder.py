from typing import Union, Tuple, cast, Optional, List

import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.sides import (get_mirror_side_name,
                                                     SideName)
from smks_core.maya.nodes.attributes.lock import (lock_item_xforms,
                                                  unlock_item_xforms)
from smks_core.maya.nodes.shapes.tools import mirror_nurbs_curve

from smks_core.maya.nodes.xforms.local_rotation_axes import show_local_axes
from smks_core.maya.display import set_color
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.create.guide_lock import create_guide_lock
from smks_core.maya.rigging.curve_tools import add_shape_scale_factor_attribute

from smks_core.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE
from smks_core.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.maya.nodes.xforms.pymel import (check_item_matrix,
                                               get_local_normalized_vector,
                                               get_distance_between_items)
from smks_core.pymonk.exceptions.limbs.limb import NoMirrorLimbError

from smks_core.pymonk.maya.builders.guide_builders._abstract_guide_builder\
    import _GuideMayaBuilder
from smks_core.pymonk.maya.constants import MIRROR_VECTOR
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.exceptions.limb_models import MirrorLimbModelError
from smks_core.pymonk.exceptions.shapes import MissingShapeError
from smks_core.pymonk.exceptions.limbs.guides import (NoGuidesError,
                                                      GuidesMismatchError,
                                                      TipGuideError,
                                                      UpGuideError)

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.maya.limb_guide_tools import (
    get_three_sided_limb_mirror_guide, get_three_sided_limb_mirror_guide_joint,
    get_three_sided_limb_mirror_guides,
    get_three_sided_limb_mirror_guide_joints)
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


class _BaseGuideBuilder(_GuideMayaBuilder):
    @staticmethod
    def _get_guide_memory(guides_memory, i):
        try:
            return guides_memory[i]
        except IndexError as e:
            LOGGER.debug(str(e))
            return None

    @staticmethod
    def _mirror_guide(guide: Transform, mirror_guide: Transform,
                      mirror_vector: Tuple[int, int , int]=MIRROR_VECTOR):
        LOGGER.debug(f'Mirroring guide: {guide} -> mirror_guide: {mirror_guide}')

        source_position = pm.xform(guide, q=True, ws=True, t=True)
        pm.xform(mirror_guide, ws=True,
                 t=[a * b for a, b in zip(source_position, mirror_vector)])
        mirror_guide.radius.set(guide.radius.get())

    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.GUIDE_SYSTEM_NODES)

    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_FK_CONTROLLER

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
            self, i, splits_amount: int,
            guide_memory: Union[Transform, Joint]=None) -> Tuple[float, float, float]:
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
            return pm.xform(guide_memory, q=True, ws=True, t=True)
        else:
            return self._get_default_split_position(i, splits_amount)

    def _get_parent_limb_guide_joint(
            self) -> Optional[Union[Transform, Joint]]:
        """
        Returns:
            best parent's guide_joint, usually, last_guide_joint
        """
        if not self.parent:
            return None
        if self.parent.is_root:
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
            pm.aimConstraint(self.limb.guides[i + sign], joint,
                             aimVector=[sign * _ for _ in
                                        self.limb.aim_vector],
                             upVector=self.limb.up_vector,
                             worldUpType='object',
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
                if self.shape_preset == ShapePreset.CIRCLE:
                    LOGGER.info(f'self.core_name: {self.naming.core_name}')
                    make_circle_node = self._create_node(
                        MayaNodeType.MAKE_NURB_CIRCLE,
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

    def lock_guide(self, guide: Transform):
        """

        Args:
            guide:

        Returns:

        """
        LOGGER.info(f'Locking guide {guide}...')
        # lock_item = create.locator(guide,
        #                            matrix=pm.xform(guide, q=True, ws=True,
        #                                            matrix=True),
        #                            parent=None,
        #                            extra_part='lock',
        #                            transform_type=DEFAULT_TRANSFORM_TYPE)
        lock_item = create_guide_lock(
            guide, matrix=pm.xform(guide, q=True, ws=True, matrix=True),
            parent=self.root.guide_locks_grp,
            # extra_part='lock',
            scale=(guide.radius.get() * .75,) * 3,
            shape_preset=ShapePreset.AXES,
            line_width=PymonkEnum.CONTROLLER_WIDTH,
            transform_type=DEFAULT_TRANSFORM_TYPE)
        pm.parentConstraint(lock_item, guide)

        lock_item_xforms(guide)
        set_color(lock_item, self.GuideColors.LOCK_LOC)
        set_color(guide, self.GuideColors.LOCKED)

    def unlock_guide(self, guide):
        """

        Args:
            guide:

        Returns:

        """
        LOGGER.info(f'Unlocking guide {guide}...')
        constraints = set(pm.listConnections(guide, s=True, d=False,
                                             type='constraint'))

        source_connections = set(pm.listConnections(constraints, s=True,
                                                    d=False, type='transform'))
        LOGGER.info(f'source_connections: {source_connections}')
        dest_connections = set(pm.listConnections(constraints, s=False,
                                                  d=True, type='transform'))
        LOGGER.info(f'dest_connections: {dest_connections}')
        transform = source_connections.difference(dest_connections)
        LOGGER.info(f'transform: {transform}')
        if not transform:
            raise RuntimeError(f'Unable to identify any lock locator '
                               f'constraining guide {guide}')
        matrix = pm.xform(guide, q=True, ws=True, matrix=True)
        pm.delete(transform)

        self._set_guide_color(guide)
        unlock_item_xforms(guide)
        pm.xform(guide, ws=True, matrix=matrix)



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

    @staticmethod
    def _check_guides_amount(source_guides: List[Transform],
                             destination_guides: List[Transform]):
        """

        Args:
            source_guides:
            destination_guides:

        Raises:
            GuidesMismatchError: if the amount of source and destination
            guides are different.
        """
        source_guides_amount = len(source_guides)
        destination_guides_amount = len(destination_guides)
        if source_guides_amount != destination_guides_amount:
            raise GuidesMismatchError(
                    f'source {source_guides_amount} and destination '
                    f'{destination_guides_amount} guides do not have the same '
                    f'amount.')

    def _mirror_guides(self,
                       guides: List[Transform],
                       mirror_guides: List[Transform],
                       mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR):
        LOGGER.info(f'guides: {guides}')
        LOGGER.info(f'mirror_guides: {mirror_guides}')

        LOGGER.info(f'mirror_vector: {mirror_vector}')

        for guide, mirror_guide in zip(guides, mirror_guides):
            self._mirror_guide(guide, mirror_guide, mirror_vector=mirror_vector)

    @staticmethod
    def _mirror_guide_joints(guide_joints, mirror_guide_joints):
        LOGGER.info(f'guide_joints: {guide_joints}')
        LOGGER.info(f'mirror_guide_joints: {mirror_guide_joints}')

        for guide_joint, mirror_guide_joint in zip(
                guide_joints, mirror_guide_joints):
            mirror_guide_joint.radius.set(guide_joint.radius.get())

    @classmethod
    def _mirror_custom_shapes(cls, guide_joints, mirror_guide_joints):
        LOGGER.info(f'guide_joints: {guide_joints}')
        LOGGER.info(f'mirror_guide_joints: {mirror_guide_joints}')

        for guide_joint, mirror_guide_joint in zip(guide_joints,
                                                   mirror_guide_joints):
            mirror_guide_joint.radius.set(guide_joint.radius.get())
            source_shape = guide_joint.getShape()
            dest_shape = mirror_guide_joint.getShape()
            if not all([source_shape, dest_shape]):
                raise MissingShapeError('Expected both source and dest '
                                        f'shapes, got: {source_shape}, '
                                        f'{dest_shape} ')
            mirror_nurbs_curve(source_shape, dest_shape)

    @staticmethod
    def _get_limb_guides(limb: MayaLimb) -> Optional[List[Transform]]:
        try:
            source_guides = limb.get_guides_for_placement()
            if source_guides:
                return source_guides
            LOGGER.warning(f'Limb {limb} has no guides.')
            return None
        except NoGuidesError as e:
            LOGGER.warning(str(e))
            return None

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
        mirror_guide_joints = self._get_three_sided_limb_mirror_guide_joints(
                from_side)
        return mirror_guides, mirror_guide_joints

    def _get_single_sided_limb_mirror_guides_and_joints(
            self) -> Tuple[List[Transform], List[Transform]]:
        mirror_limb = self.mirror_limb
        LOGGER.info(f'    mirror_limb: {mirror_limb}')
        if not self._mirror_limb_is_valid(mirror_limb):
            raise NoMirrorLimbError(f'mirror_limb: {mirror_limb} is not valid '
                                    f'for mirror and will be skipped.')
        mirror_guides = self._get_limb_guides(mirror_limb)
        mirror_guide_joints = mirror_limb.guide_joints
        return mirror_guides, mirror_guide_joints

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
            return self.limb.guides

    def _get_guide_joins_to_mirror(self, from_side):
        if self.limb.is_three_sided:
            return self.limb.get_guide_joints_from_side(from_side)
        else:
            return self.limb.guide_joints

    def mirror(self,
               from_side: SideName.LEFT,
               mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR,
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

        guides = self._get_limb_guides(limb)
        if not guides:
            return

        LOGGER.info(f'Mirroring {limb}...')

        mirror_guides, mirror_guide_joints = self._get_mirror_guide_tuple(
                from_side)

        guides_to_mirror = self._get_guides_to_mirror(from_side)
        LOGGER.info(f'guides_to_mirror: {guides_to_mirror}')
        LOGGER.info(f'mirror_guides: {mirror_guides}')
        self._check_guides_amount(guides_to_mirror, mirror_guides)
        self._mirror_guides(guides_to_mirror, mirror_guides,
                            mirror_vector=mirror_vector)

        guide_joints_to_mirror = self._get_guide_joins_to_mirror(from_side)
        self._mirror_guide_joints(guide_joints_to_mirror, mirror_guide_joints)
        if custom_shapes:
            self._mirror_custom_shapes(guide_joints_to_mirror,
                                       mirror_guide_joints)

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
        LOGGER.info(f'self.naming.core_name: {self.naming.core_name}')
        LOGGER.info(f'self.naming.side: {self.naming.side}')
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

                guide_memory = self._get_guide_memory(guides_memory, i)
                split_position = self._get_split_position(i, splits_amount,
                                                          guide_memory)

                pm.xform(split_guide, ws=True, t=split_position)
                if guide_memory:
                    guide_memory_shape = guide_memory.getShape()
                    scale_x = guide_memory_shape.localScaleX.get()
                    split_joint.radius.set(scale_x)

    def build(self):
        LOGGER.info(f'self.naming.core_name: {self.naming.core_name}')
        LOGGER.info(f'self.naming.side: {self.naming.side}')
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
