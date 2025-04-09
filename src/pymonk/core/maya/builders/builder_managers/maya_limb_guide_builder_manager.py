from typing import Optional, List

import pymel.core as pm

from smks_core.src.logging import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR

from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.naming_conventions.sides import SideName

from smks_core.src.maya.nodes.xforms.pymel import (get_local_normalized_vector,
                                                   get_distance_between_items)
from smks_core.src.pymonk.core.exceptions.limbs.guides import (BaseGuideError,
                                                               NoGuidesError,
                                                               TipGuideError,
                                                               UpGuideError)
from smks_core.src.pymonk.core.limbs.limb_builder_manager import (
    LimbBuilderManager)
from smks_core.src.pymonk.core.maya.builders.builders_registry_setup import (
    get_guide_builders)
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.pymonk.core.maya.builders.guide_builders.guide_builder\
    import GuideBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.utils import (
    get_selected_guides)
from smks_core.src.pymonk.core.maya.limb_tools import get_or_create_mirror_limb

from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_limb_model)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.python.maths.vectors.data_formats import Vector3


class MayaLimbGuideBuilderManager(LimbBuilderManager):
    category = Category.GUIDE
    function = get_guide_builders

    @property
    def guide_builder(self):
        guide_builders = self.get_builders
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

    def delete_guide_elements(self, limb, memory_locs=True):
        """
        Delete all the guide elements of the given pymel limbs and reset all
        its guides attributes
        """
        model = limb.model
        if not limb.elements.guides:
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
    def update_name(self, limb) -> Optional[str]:
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        Returns:
            New name if renamed, else None
        """
        new_name = limb.naming_convention.get_name(
                core_name=limb.unique_label,
                item_type=RigDagType.LIMB,
                side=limb.attribute.side,
                extra_part='')
        model = limb.model
        if model.nodeName() != new_name:
            return pm.rename(model, new_name)
        return None
    
    @classmethod
    def get_builders(cls, limb) -> List[GuideBuilder]:
        return super().get_builders(limb)

    @classmethod
    def build(cls, limb, recursive=False):
        for builder in cls.get_builders(limb):
            builder.build()
            # builder.post_create()

    def mirror_guides(self, limb, from_side=SideName.LEFT,
                      mirror_vector: Vector3=MIRROR_VECTOR,
                      custom_shapes=False):
        """
        Get mirror limb, if any, and runs its guide_builder.mirror method.
        If recursive argument is set to True, also runs on every child limb
        with the same side as from_side
        Args:
            limb:
            from_side: Side name from which operate the mirror (example: from
            Left to Right). (str)
            mirror_vector: (tuple)
            custom_shapes: set to True to also mirror the guides shape (bool)
        """
        LOGGER.info(f'Mirroring {limb}...')
        LOGGER.info(f'from_side: {from_side}')
        LOGGER.info(f'mirror_vector: {mirror_vector}')
        LOGGER.info(f'custom_shapes: {custom_shapes}')
        if limb.is_sided and limb.attribute.side == from_side:
            mirror_limb = get_or_create_mirror_limb(limb.root, limb)
            LOGGER.info(f'    mirror_limb: {mirror_limb}')
            if mirror_limb:
                LOGGER.info(f'custom_shapes: {custom_shapes}')
                self.guide_builder.mirror(mirror_limb=mirror_limb,
                                          mirror_vector=mirror_vector,
                                          custom_shapes=custom_shapes)
                LOGGER.info(f'        {limb} has been mirrored.')
            else:
                LOGGER.info(f'        {limb} has no mirror limb and has been '
                            f'skipped.')
        else:
            LOGGER.info(f'    {limb} is not from side {from_side} and '
                        f'has been skipped.')
        # limb.progress.run_progress_handlers()

        # if recursive:
        #     for child in get_children_limbs(limb):
        #         child.progress.add_handlers(limb.progress.handlers)
        #         child.guide.mirror_guides(from_side=from_side,
        #                                    mirror_vector=mirror_vector,
        #                                    custom_shapes=custom_shapes,
        #                                    recursive=recursive)

    def _lock_guides(self):
        """
        Lock selected guides
        """
        selected_guides = get_selected_guides()
        LOGGER.info(f'Locking {len(selected_guides)} selected guides...')
        for guide in selected_guides:
            # self.asset.guide_builder.lock_guide(guide)  # TODO - FIX
            self.guide_builder.mirror()


    @classmethod
    def delete(cls, limb, memory_locs: bool=False, recursive: bool=False):
        """
        Delete the rig nodes of the limb.
        Args:
            limb:
            memory_locs: (bool)
            recursive: Applies to all the limb's children if True.
        """
        if recursive:
            for child in get_children_limbs(limb):
                child.progress.add_handlers(limb.progress.handlers)
                cls.delete(child, memory_locs=memory_locs, recursive=recursive)
        LOGGER.info(f'Deleting: {limb} guides...')
        for builder in cls.get_builders(limb):
            builder.delete()
            if memory_locs:
                builder.delete_memory_locs()
        limb.progress.run_progress_handlers()
