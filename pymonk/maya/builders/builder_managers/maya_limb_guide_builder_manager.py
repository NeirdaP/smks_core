from typing import List, Optional

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.enums import RiggingNodeType
from smks_core.maya.nodes.attributes.attribute_types import StringAttr

from smks_core.maya.nodes.xforms.pymel import (get_local_normalized_vector,
                                               get_distance_between_items)
from smks_core.pymonk.limbs.base_limb_builder_manager import (
    BaseLimbBuilderManager)

from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.pymonk.exceptions import (NoGuidesError, BaseGuideError,
                                         TipGuideError, UpGuideError)
from smks_core.pymonk.maya.maya_limb_models.limb_model_decorators import (
    unlock_limb_model)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import (get_mirror_limb,
                                                              get_children_limbs)
from smks_core.python.object_types import check_type

from smks_core.python.serialization import deserialize_list


class MayaLimbGuideBuilderManager(BaseLimbBuilderManager):
    def get_conditional_builders(self,
                                 holder_attr_name: StringAttr) -> List[tuple]:
        """
        Return a tuple of every builder name if their condition is set to True
        in the input_tuples_list.
        Args:
            holder_attr_name:

        Returns:
            Tuple((condition, builder_name), ...)
        """
        if not isinstance(holder_attr_name, StringAttr):
            TypeError(f'Expected an attribute name of type AttributeModel, '
                      f'got: {holder_attr_name} of type: '
                      f'{type(holder_attr_name)}.')
        serialized_list = self.limb.attribute.get_value(holder_attr_name)
        return deserialize_list(serialized_list)

    def __init__(self, limb: MayaLimb):
        check_type(limb, MayaLimb)
        super().__init__(limb)

    @property
    def guide_builder_names(self):
        settings = self.limb.settings
        return self._get_active_builders(settings.conditional_guide_builders)

    @property
    def guide_builders(self) -> List:
        return self.get_builders(self.limb, self.guide_builder_names)

    @property
    def guide_builder(self):
        guide_builders = self.guide_builders
        builders_amount = len(guide_builders)
        assert builders_amount, (f'Expected a guide_builder for {self}, got: '
                                 f'{builders_amount}.')
        assert builders_amount == 1, (f'Expected only one single '
                                      f'guide_builder for {self}, '
                                      f'got {builders_amount}.')
        guide_builder = guide_builders[0]
        return guide_builder

    def unparent_child_limbs(self):
        """
        Un-parent every child to prevent them from being deleted.
        Returns:

        """
        for child in get_children_limbs(self.limb):
            try:
                pm.parent(child.base_guide, self.limb.elements.guides_grp)
            except (NoGuidesError, BaseGuideError) as e:
                LOGGER.warning(str(e))

    def store_limb_directions(self):
        """
        Calculate current direction and up_direction normalized vectors and
        store them in their respective PymelLimb attributes
        """
        model = self.limb.model
        if not isinstance(model, MayaLimbModel):
            raise TypeError(f'Expected a PymelLimb, got {model} (type: '
                            f'{type(model)})')
        base_guide = self.limb.elements.base_guide

        try:
            tip_guide = self.limb.elements.tip_guide
        except TipGuideError:
            tip_guide = None

        try:
            up_guide = self.limb.elements.up_guide
        except UpGuideError:
            up_guide = None

        if up_guide:
            try:
                self.limb.attribute.up_direction = get_local_normalized_vector(
                        base_guide, up_guide)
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

    def delete_guide_elements(self, memory_locs=True):
        """
        Delete all the guide elements of the given pymel limbs and reset all
        its guides attributes
        """
        model = self.limb.model
        if not self.limb.elements.guides:
            raise NoGuidesError(f'Limb {model} does not have any guide to '
                                f'delete.')

        self.unparent_child_limbs()

        stored_matrix = pm.xform(model, q=True, ws=True, m=True)

        if memory_locs:
            # store split guide's matrices
            self.guide_builder.store_split_guides_matrices()

        self.store_limb_directions()

        self.guide_builder.delete()
        self.guide_builder.restore_matrix(stored_matrix)

    @unlock_limb_model
    def update_name(self) -> Optional[str]:
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        Returns:
            New name if renamed, else None
        """
        new_name = self.limb.naming_convention.get_name(
                core_name=self.limb.unique_label,
                item_type=RiggingNodeType.LIMB,
                side=self.limb.attribute.side,
                extra_part='')
        model = self.limb.model
        if model.nodeName() != new_name:
            return pm.rename(model, new_name)
        return None

    def build_guide_elements(self):
        # Create an instance of GuideBuilder
        for guide_builder in self.guide_builders:
            # Ask the guide_builder to create the guides
            guide_builder.build()
            guide_builder.post_create()
        self.limb.progress.run_progress_handlers()

    def build(self, recursive=False):
        self.build_guide_elements()
        if recursive:
            for child in get_children_limbs(self.limb):
                child.progress.add_handlers(self.limb.progress.handlers)
                child.guide.build(recursive=recursive)

    def mirror_guides(self, from_side=PymonkEnum.LEFT,
                      mirror_vector=(-1, 1, 1), custom_shapes=False,
                      recursive=False):
        """
        Get mirror limb, if any, and runs its guide_builder.mirror method.
        If recursive argument is set to True, also runs on every child limb
        with the same side as from_side
        Args:
            from_side: Side name from which operate the mirror (example: from
            Left to Right). (str)
            mirror_vector: (tuple)
            custom_shapes: set to True to also mirror the guides shape (bool)
            recursive: (bool)
        """
        LOGGER.info(f'Mirroring {self}...')
        LOGGER.info(f'from_side: {from_side}')
        LOGGER.info(f'mirror_vector: {mirror_vector}')
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        LOGGER.info(f'recursive: {recursive}')
        if self.limb.is_sided and self.limb.attribute.side == from_side:
            mirror_limb = get_mirror_limb(self.limb)
            LOGGER.info(f'    mirror_limb: {mirror_limb}')
            if mirror_limb:
                LOGGER.info(f'custom_shapes: {custom_shapes}')
                self.guide_builder.mirror(mirror_limb=mirror_limb,
                                          mirror_vector=mirror_vector,
                                          custom_shapes=custom_shapes)
                LOGGER.info(f'        {self} has been mirrored.')
            else:
                LOGGER.info(f'        {self} has no mirror limb and has been '
                            f'skipped.')
        else:
            LOGGER.info(f'    {self} is not from side {from_side} and '
                        f'has been skipped.')
        self.limb.progress.run_progress_handlers()
        if recursive:
            for child in get_children_limbs(self.limb):
                child.progress.add_handlers(self.limb.progress.handlers)
                child.guide.mirror_guides(from_side=from_side,
                                           mirror_vector=mirror_vector,
                                           custom_shapes=custom_shapes,
                                           recursive=recursive)

    def delete(self, memory_locs: bool=False, recursive: bool=False):
        """
        Delete the rig nodes of the limb.
        Args:
            memory_locs: (bool)
            recursive: Applies to all the limb's children if True.
        """
        if recursive:
            for child in get_children_limbs(self.limb):
                child.progress.add_handlers(self.limb.progress.handlers)
                child.guide.delete(memory_locs=memory_locs,
                                    recursive=recursive)
        LOGGER.info(f'Deleting: {self.limb} guides...')
        for builder in self.guide_builders:
            builder.delete()
            if memory_locs:
                builder.delete_memory_locs()
        self.limb.progress.run_progress_handlers()
