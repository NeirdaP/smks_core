from typing import List, Optional

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION_NAME

from smks_core.maya.naming_conventions.enums import RiggingNodeType

from smks_core.maya.nodes.xforms.pymel import (get_local_normalized_vector,
                                               get_distance_between_items)
from smks_core.pymonk.assets.maya._maya_asset_structure_manager import \
    _MayaAssetStructureManager
from smks_core.pymonk.assets.maya.builders.abstract_builder import (
    AbstractBuilder)
from smks_core.pymonk.assets.maya.builders.builders_factory import (
    BuildersFactory)
from smks_core.pymonk.assets.maya.builders.guide_builders import GuideBuilder

from smks_core.pymonk.assets.maya.builders.tools import check_builder_name
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import \
    MayaLimbModel
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import \
    LimbSettings

from smks_core.pymonk.exceptions import (NoGuidesError, BaseGuideError,
                                         TipGuideError, UpGuideError,
                                         MissingLimbModelAttributeError, )

from smks_core.maya.attributes.attribute_types import StringAttr
from smks_core.pymonk.assets.maya.limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_decorators import (
    unlock_model)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.python.serialization import deserialize_list


class _MayaLimbGuidesBuilderManager(MayaLimbModelManager):

    def _get_active_builder(self, attr_name, builder_name) -> Optional[str]:
        if attr_name is True:
            return builder_name
        try:
            if self.get_attribute_value(attr_name):
                return builder_name
        except MissingLimbModelAttributeError:
            return None

    def get_conditional_builders(
            self, holder_attr_name: StringAttr) -> List[tuple]:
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
        serialized_list = self.get_attribute_value(holder_attr_name)
        return deserialize_list(serialized_list)

    def _get_active_builders(self, conditional_builders: List[tuple]) -> tuple:
        """
        Return a tuple of every builder name if their condition from the
        conditional_builders list is met.
        Args:
            conditional_builders:

        Returns:
            List of activated builders from the conditional builders.

        """
        builder_names = []
        for condition, builder_name in conditional_builders:
            active_builder = self._get_active_builder(condition, builder_name)
            if active_builder:
                check_builder_name(active_builder)
                builder_names.append(active_builder)
        return tuple(builder_names)

    def __init__(self,
                 model: MayaLimbModel=None,
                 limb_type: str=None,
                 limb_settings: LimbSettings=None,
                 parent=None,
                 position=None,
                 naming_convention_name: str=DEFAULT_NAMING_CONVENTION_NAME):
        super().__init__(model=model,
                         limb_type=limb_type,
                         limb_settings=limb_settings,
                         parent=parent,
                         position=position,
                         naming_convention_name=naming_convention_name)

        self._asset_structure_controller = _MayaAssetStructureManager(
            model=self.model, limb_type=limb_type, limb_settings=limb_settings,
            parent=parent, position=position,
            naming_convention_name=naming_convention_name)

    @property
    def structure(self):
        return self._asset_structure_controller

    def set_build_type(self, new_build_type):
        self.build_type = new_build_type

    def initialize_conditional_builders(self, conditional_builders_list):
        LOGGER.info(f'initializing conditional builders: '
                    f'{conditional_builders_list}')
        self.set_guide_builder_names(conditional_builders_list)

    @property
    def guide_builder_names(self):

        # settings = self.build_settings
        settings = self.limb_settings
        return self._get_active_builders(settings.conditional_guide_builders)

    def _get_builder_instances(self, builder_names) -> List[AbstractBuilder]:
        return BuildersFactory.get_builders(builder_names, self.model,
                                            self.limb_settings)

    @property
    def guide_builders(self) -> List[GuideBuilder]:
        return self._get_builder_instances(self.guide_builder_names)

    @property
    def guide_builder(self) -> GuideBuilder:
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
        for child in self.children:
            try:
                pm.parent(child.base_guide, self.guides_grp)
            except (NoGuidesError, BaseGuideError) as e:
                LOGGER.warning(str(e))

    def store_limb_directions(self):
        """
        Calculate current direction and up_direction normalized vectors and
        store them in their respective PymelLimb attributes
        """
        model = self.model
        if not isinstance(model, self._LIMB_MODEL_TYPE):
            raise TypeError(f'Expected a PymelLimb, got {model} (type: '
                            f'{type(model)})')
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
                self.up_direction = get_local_normalized_vector(base_guide,
                                                                up_guide)
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

        if tip_guide:
            try:
                self.direction = get_local_normalized_vector(base_guide,
                                                             tip_guide)
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

            self.length = get_distance_between_items(base_guide, tip_guide)

    def delete_guide_elements(self, memory_locs=True):
        """
        Delete all the guide elements of the given pymel limbs and reset all
        its guides attributes
        """
        model = self.model
        if not self.guides:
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

    @unlock_model
    def update_name(self) -> Optional[str]:
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        Returns:
            New name if renamed, else None
        """
        new_name = self.naming_convention.get_name(
            core_name=self.unique_label, item_type=RiggingNodeType.LIMB,
            side=self.side, extra_part='')
        model = self.model
        if model.nodeName() != new_name:
            return pm.rename(model, new_name)
        return None

    def build_guide_elements(self):
        # Create an instance of GuideBuilder
        for guide_builder in self.guide_builders:
            # Ask the guide_builder to create the guides
            guide_builder.build()
            guide_builder.post_create()
        self.run_progress_handlers()

    def build_guides(self, recursive=False):
        self.build_guide_elements()
        if recursive:
            for child in self.children:
                child.add_handlers(self.handlers)
                child.build_guides(recursive=recursive)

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
        if self.is_sided and self.side == from_side:
            mirror_limb = self.get_mirror_limb()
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
        self.run_progress_handlers()
        if recursive:
            for child in self.children:
                child.add_handlers(self.handlers)
                child.mirror_guides(from_side=from_side,
                                    mirror_vector=mirror_vector,
                                    custom_shapes=custom_shapes,
                                    recursive=recursive)

    # def delete_guides(self, memory_locs=True, recursive=False):
    #     """
    #     Recursively delete the guides of the given pymel limbs and the guides
    #     of all its children
    #     """
    #     LOGGER.info(f'Deleting: {self} guides...')
    #     if recursive:
    #         for child in self.children:
    #             child.add_handlers(self.handlers)
    #             child.delete_guides(memory_locs=memory_locs,
    #                                 recursive=recursive)
    #     try:
    #         self.delete_guide_elements(memory_locs=memory_locs)
    #     except NoGuidesError:
    #         pass

    def delete_guides(self, memory_locs: bool=False, recursive: bool=False):
        """
        Delete the rig nodes of the limb.
        Args:
            memory_locs: (bool)
            recursive: Applies to all the limb's children if True.
        """
        if recursive:
            for child in self.children:
                child.add_handlers(self.handlers)
                child.delete_guides(memory_locs=memory_locs,
                                    recursive=recursive)
        LOGGER.info(f'Deleting: {self} guides...')
        for builder in self.guide_builders:
            builder.delete()
            if memory_locs:
                builder.delete_memory_locs()
        self.run_progress_handlers()
