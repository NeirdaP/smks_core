from typing import List, Optional, Tuple

from smks_core.logging import LOGGER
from smks_core.pymonk.builder import Builder
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.pymonk.maya.constants import MIRROR_VECTOR
from smks_core.python.lists import print_list


class LimbBuilderManager(object):
    from smks_core.pymonk.maya.builders.builders_registry_setup import (
        BUILDERS_REGISTRY)
    registry = BUILDERS_REGISTRY
    category = None
    function = None

    @staticmethod
    def _get_active_builder(limb, attr_name, builder_name) -> Optional[str]:
        if attr_name is True:
            return builder_name
        try:
            if limb.attribute.get_value(attr_name):
                return builder_name
        except MissingLimbModelAttributeError:
            return None

    @classmethod
    def _get_active_builders(cls, limb,
                             conditional_builders: List[tuple]) -> List[str]:
        """
        Return a tuple of every builder name if their condition from the
        conditional_builders list is met.
        Args:
            limb:
            conditional_builders:

        Returns:
            List of activated builders from the conditional builders.

        """
        builder_names = []
        for condition, builder_name in conditional_builders:
            active_builder = cls._get_active_builder(limb, condition,
                                                     builder_name)
            if active_builder:
                builder_names.append(active_builder)
        return builder_names

    @classmethod
    def get_builder_names(cls, limb):
        settings = limb.settings
        conditional_builders = settings.get_conditional_builders(cls.category)
        return cls._get_active_builders(limb, conditional_builders)

    @classmethod
    def get_builders(cls, limb) -> List[Builder]:
        LOGGER.info(f'Getting builders for limb: {limb}...')
        LOGGER.info(f'cls.function: {cls.function}')
        builder_names = cls.get_builder_names(limb)
        print_list(builder_names, 'builder_names')
        builder_types = cls.function(builder_names)
        print_list(builder_types, 'builder_types')
        return [builder(limb) for builder in builder_types]

    @classmethod
    def build(cls, limb):
        for builder in cls.get_builders(limb):
            builder.build()
        # if recursive:
        #     for child in get_children_limbs(limb):
        #         child.progress.add_handlers(limb.progress.handlers)
        #         child.build(limb, recursive=recursive)

    @classmethod
    def delete(cls, limb):
        """
        Delete the rig nodes of the limb.
        Args:
            limb:

        Returns:
            None
        """
        # if recursive:
        #     for child in get_children_limbs(limb):
        #         child.progress.add_handlers(limb.progress.handlers)
        #         cls.delete(child, recursive=recursive)
        LOGGER.info(f'Deleting: {limb} {cls.category}...')
        for builder in cls.get_builders(limb):
            builder.delete()
        limb.progress.run_progress_handlers()

    @classmethod
    def mirror(cls, limb,
               from_side: PymonkEnum.LEFT,
               mirror_vector: Tuple[int, int, int]=MIRROR_VECTOR,
               custom_shapes: bool=False):
        for builder in cls.get_builders(limb):
            builder.mirror(from_side=from_side, mirror_vector=mirror_vector,
                           custom_shapes=custom_shapes)
