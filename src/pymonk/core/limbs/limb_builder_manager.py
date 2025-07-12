from typing import List, Optional

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.pymonk.core.builder import Builder
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.python.maths.vectors.data_formats import Vector3


def _get_active_builder(limb, attr_name, builder_name) -> Optional[str]:
    if attr_name is True:
        return builder_name
    try:
        if limb.attribute.get_value(attr_name):
            return builder_name
    except MissingLimbModelAttributeError:
        return None


def _get_active_builders(limb,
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
        active_builder = _get_active_builder(limb, condition,
                                                 builder_name)
        if active_builder:
            builder_names.append(active_builder)
    return builder_names


def get_builder_names(limb, category: Category):
    settings = limb.settings
    conditional_builders = settings.get_conditional_builders(category)
    return _get_active_builders(limb, conditional_builders)


class LimbBuilderManager:
    category = None
    function = None

    @classmethod
    def get_builders(cls, limb) -> List[Builder]:
        builder_names = get_builder_names(limb, cls.category)
        builder_types = cls.function(builder_names)
        return [builder(limb) for builder in builder_types]

    @classmethod
    def build(cls, limb):
        for builder in cls.get_builders(limb):
            builder.build()

    @classmethod
    def delete(cls, limb):
        """
        Delete the rig nodes of the limb.
        Args:
            limb:

        Returns:
            None
        """
        LOGGER.info(f'Deleting: {limb} {cls.category}...')
        for builder in cls.get_builders(limb):
            builder.delete()
        limb.progress.run_progress_handlers()

    @classmethod
    def mirror(cls, limb,
               from_side: SideName.LEFT,
               mirror_vector: Vector3=MIRROR_VECTOR,
               custom_shapes: bool=False):
        for builder in cls.get_builders(limb):
            builder.mirror(from_side=from_side, mirror_vector=mirror_vector,
                           custom_shapes=custom_shapes)
