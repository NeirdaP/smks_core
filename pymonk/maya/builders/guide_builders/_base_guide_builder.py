from typing import Union, Tuple

import pymel.core as pm
from pymel.core.nodetypes import Transform, Joint

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.lock import (lock_item_xforms,
                                                  unlock_item_xforms)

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
from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.maya.builders.guide_builders._abstract_guide_builder\
    import _AbstractGuideBuilder
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.exceptions import (MirrorLimbModelError, NoGuidesError,
                                         GuidesMismatchError, TipGuideError,
                                         UpGuideError)

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


class _BaseGuideBuilder(_AbstractGuideBuilder):
    @staticmethod
    def _get_guide_memory(guides_memory, i):
        try:
            return guides_memory[i]
        except IndexError as e:
            LOGGER.debug(str(e))
            return None

    def __init__(self, limb: Limb):
        super().__init__(limb)
        self.limb.connections.delete_attributes.add(
                AttributeRegistry.GUIDE_SYSTEM_NODES)

    @property
    def guides_memory(self):
        return self.limb.elements.get_elements(AttributeRegistry.GUIDES_MEMORY)

    @property
    def shape_preset(self):
        return PymonkEnum.DEFAULT_FK_CONTROLLER


    def _get_default_split_position(
            self, i, splits_amount) -> Tuple[float,float, float]:
        """
        Calculate split position base on guide index, splits amount on the
        limbs, limbs direction, limbs up direction and base limbs position.
        Args:
            i:
            splits_amount:

        Returns:
            split 3d position
        """
        split_position = [
            (dir_ * self.length * (i + 1) / splits_amount) + _base +
            (up_ * .02 * self.length)
            for dir_, up_, _base
            in zip(self.direction, self.up_direction,
                   self.base_position)]
        return tuple(split_position)

    def _get_split_position(
            self, i, splits_amount: int,
            guide_memory: Union[Transform, Joint]=None) -> Tuple[float,
    float, float]:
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

    def _get_parent_limb_guide_joint(self):
        """
        :return: best parent's guide_joint, usually, last_guide_joint
        :rtype: Pymel instance of parent limbs guide_joint node
        """
        if not self.limb.parent:
            return None
        if self.limb.parent.is_root:
            return self.guide_joints_grp
        else:
            return self.limb.parent.last_guide_joint

    def _create_guide_joints(self):
        LOGGER.info('Create guide_joints...')
        guides = self.limb.elements.split_guides
        guides.insert(0, self.base_guide)
        LOGGER.debug(f'Creating joints for guides: {guides}')
        for i, guide in enumerate(guides):
            LOGGER.debug(f'{guide}')
            if i:
                parent = self.limb.elements.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint = self._create_guide_joint(i, parent=parent)
            joint.radius.set(self.limb.attribute.radius)
            show_local_axes(joint)
            pm.pointConstraint(guide, joint)

            # orient guide_joint
            sign = -1 if guide == self.tip_guide else 1
            pm.aimConstraint(self.limb.elements.guides[i + sign], joint,
                             aimVector=[sign * _ for _ in
                                        self.limb.attribute.aim_vector],
                             upVector=self.limb.attribute.up_vector,
                             worldUpType='object',
                             worldUpObject=self.up_guide)
            joint.t.set(lock=True)
            joint.r.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(lock=True)

    def _create_guide_controllers(self):
        LOGGER.info('Creating guide_controllers...')
        for i, guide_joint in enumerate(self.limb.elements.guide_joints):
            size = guide_joint.radius.get() * PymonkEnum.CONTROLLER_SCALE_RATIO
            shapes = self._create_joint_shape(joint=guide_joint,
                                              shape_preset=self.shape_preset,
                                              color=self.limb.attribute.color)
            for j, shape in enumerate(shapes):
                if self.shape_preset == ShapePreset.CIRCLE:
                    make_circle_node = self._create_node(
                        MayaNodeType.MAKE_NURB_CIRCLE,
                        extra_part=f'{i + 1}_jntSha{j}',
                        pymonk_type=AttributeRegistry.GUIDE_SYSTEM_NODES)
                    pm.connectAttr(make_circle_node.outputCurve, shape.create)
                    pm.connectAttr(guide_joint.radius, make_circle_node.radius)
                    pm.connectAttr(self.aim_vector_attr,
                                   make_circle_node.normal)
                    if not i:
                        self.limb.connections.connect_attr(
                                make_circle_node.radius,
                                          self.limb.attribute.radius_attr)
                else:
                    scale_factor_attribute = add_shape_scale_factor_attribute(
                        shape)
                    for axis in pm.listAttr(scale_factor_attribute)[1:]:
                        destination_attribute = \
                            f'{scale_factor_attribute.node()}.{axis}'
                        pm.connectAttr(guide_joint.radius,
                                       destination_attribute)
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
            parent=self.guide_locks_grp,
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

        :param guide:
        :type guide:
        :return:
        :rtype:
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

    @staticmethod
    def _mirror_nurbs_curve(source_shape, dest_shape):
        LOGGER.info(f'Mirroring source_shape: {source_shape} -> '
                     f'dest_shape: {dest_shape}...')
        source_points = pm.ls(f'{source_shape}.cv[*]', fl=True)
        dest_points = pm.ls(f'{dest_shape}.cv[*]', fl=True)

        pm.connectAttr(source_shape.worldSpace[0], dest_shape.create,
                       force=True)
        for source_cv, dest_cv in zip(source_points, dest_points):
            position = source_cv.getPosition(space="world")
            mirror_vector = [-1, 1, 1]
            mirror_position = [a * b for a, b in zip(position, mirror_vector)]
            dest_cv.setPosition(mirror_position, space="world")
        pm.refresh()
        pm.disconnectAttr(source_shape.worldSpace[0], dest_shape.create)

    def mirror(self, mirror_limb, mirror_vector=(-1, 1, 1),
               custom_shapes=False):
        """
        Mirror guides based on given mirror_limb
        Args:
            mirror_limb:
            mirror_vector:
            custom_shapes:

        Returns:

        """
        mirror_limb_model = mirror_limb.model
        if mirror_limb_model == self.limb.model:
            raise MirrorLimbModelError(
                    f'Expected a mirror_limb.model different from self.model '
                    f'({self.limb.model}), got: {mirror_limb.model}.')

        auto_mirror = mirror_limb.auto_mirror
        LOGGER.info(f'mirror_limb: {mirror_limb}.auto_mirror:'
                    f' {mirror_limb.auto_mirror}')
        if not auto_mirror:
            LOGGER.info(f'mirror_limb.models {mirror_limb.model} has '
                        f'auto_mirror {auto_mirror} and will be ignored.')
            return
        try:
            source_guides = self.limb.elements.get_guides_for_placement()
        except NoGuidesError as e:
            LOGGER.warning(str(e))
            source_guides = []
        destination_guides = mirror_limb.get_guides_for_placement()
        source_guides_amount = len(source_guides)
        destination_guides_amount = len(destination_guides)
        if source_guides_amount != destination_guides_amount:
            raise GuidesMismatchError(
                f'source {source_guides_amount} and destination '
                f'{destination_guides_amount} guides do not have the same '
                f'amount.')
        for source_guide, destination_guide in zip(source_guides,
                                                   destination_guides):
            LOGGER.debug(f'Mirroring source_guide: {source_guide} -> '
                         f'destination_guide: {destination_guide}')

            source_position = pm.xform(source_guide, q=True, ws=True, t=True)
            pm.xform(destination_guide, ws=True, t=[a * b for a, b in zip(
                source_position, mirror_vector)])
            destination_guide.radius.set(source_guide.radius.get())

        source_guide_joints = self.limb.elements.guide_joints
        LOGGER.info(f'source_guide_joints: {source_guide_joints}')
        destination_guide_joints = mirror_limb.guide_joints
        LOGGER.info(f'destination_guide_joints: {destination_guide_joints}')
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        for source_guide_joint, destination_guide_joint in zip(
                source_guide_joints, destination_guide_joints):
            destination_guide_joint.radius.set(source_guide_joint.radius.get())
            if custom_shapes:
                LOGGER.info('Mirroring custom_shapes...')
                source_shape = source_guide_joint.getShape()
                LOGGER.info(f'source_shape: {source_shape}')
                dest_shape = destination_guide_joint.getShape()
                LOGGER.info(f'dest_shape: {dest_shape}')
                if source_shape and dest_shape:
                    self._mirror_nurbs_curve(source_shape, dest_shape)

        # message = 'Mirror limbs guides complete'
        # return message

    def _delete_memory_locators(self):
        LOGGER.info(f'Deleting {len(self.guides_memory)} guides_memory...')
        pm.delete(self.guides_memory)

    def store_split_guides_matrices(self):
        self._delete_memory_locators()
        split_guides = self.limb.elements.split_guides
        split_guide_joints = self.split_guide_joints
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
                    f'guide_{i + 2}_memory', parent=self.guide_helpers_grp,
                    pymonk_type=AttributeRegistry.GUIDES_MEMORY)
            pm.xform(memory_locator, ws=True, matrix=matrix)
            radius = guide_joint.radius.get()
            for shape in memory_locator.getShapes():
                shape.localScale.set(*[radius, ] * 3)

    def _create_and_constrain_guides_and_guide_joints(self):
        """
        Create the limbs guides, constraint pymel_limbs with root_guide,
        create_guide_joints and guide_controllers .
        """
        LOGGER.info('Create and constraint guides and guide_joints...')
        self._create_guides()
        self._constrain_pymel_limb()
        self._create_guide_joints()
        self._create_guide_controllers()

    def _restore_guides_position(self):
        splits = self.limb.elements.split_guides
        split_joints = self.split_guide_joints

        if len(self.limb.elements.guides) > 1:

            splits_amount = len(splits) + 1
            guides_memory = self.guides_memory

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
        self._check_existing_guides()
        self._create_and_constrain_guides_and_guide_joints()
        if not len(self.limb.elements.guides) > 1:
            return
        self._create_guide_curve()

    def store_limb_directions(self):
        """
        Calculate current direction and up_direction normalized vectors and
        store them in their respective PymelLimb attributes
        """
        base_guide = self.base_guide

        try:
            tip_guide = self.tip_guide
        except TipGuideError:
            tip_guide = None

        try:
            up_guide = self.up_guide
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
