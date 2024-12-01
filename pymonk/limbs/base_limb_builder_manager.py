from typing import List, Optional, Type

from smks_core.pymonk.builder import Builder
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.limb import Limb
from smks_core.python.object_types import check_type


class BaseLimbBuilderManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)
        check_type(limb, Limb, 'limb')

    def _get_active_builder(self, attr_name, builder_name) -> Optional[str]:
        if attr_name is True:
            return builder_name

        try:
            if self.limb.attribute.get_value(attr_name):
                return builder_name
        except MissingLimbModelAttributeError:
            return None

    def _get_active_builders(self,
                             conditional_builders: List[tuple]) -> List[str]:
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
                builder_names.append(active_builder)
        return builder_names

    @staticmethod
    def get_builders(limb: Limb,
                     builder_names: List[str]) -> List[Builder]:
        from smks_core.pymonk.maya.builders.builders_registry_setup import (
            BUILDERS_REGISTRY)
        builder_types = BUILDERS_REGISTRY.get_builders(builder_names)
        return [builder(limb) for builder in builder_types]
