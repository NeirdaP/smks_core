from abc import abstractmethod
from typing import List

from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings


class _MayaLimbAbstractBuilderManager(object):
    @staticmethod
    def get_builders(builder_names: List, model: MayaLimbModel,
                     limb_settings: LimbSettings) -> List:
        from smks_core.pymonk.maya.builders.builders_registry_setup import (
            BUILDERS_REGISTRY)
        builder_types = BUILDERS_REGISTRY.get_builders(builder_names)
        return [builder(model, limb_settings) for builder in builder_types]

    def __init__(self):
        super().__init__()

    def _get_builder_instances(self, builder_names) -> List:
        return self.get_builders(builder_names, self.model, self.limb_settings)

    @abstractmethod
    def build(self):
        ...
