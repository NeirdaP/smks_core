from typing import List

from smks_core.pymonk.assets.maya.builders.abstract_builder import (
    AbstractBuilder)
from smks_core.pymonk.assets.maya.builders.builders_registry_setup import (
    BUILDERS_REGISTRY)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)


class BuildersFactory(object):
    def __init__(self):
        super().__init__()

    @staticmethod
    def get_builders(builder_names: List, model: MayaLimbModel,
                     limb_settings: LimbSettings) -> List[AbstractBuilder]:
        builder_types = BUILDERS_REGISTRY.get_builders(builder_names)
        return [builder(model, limb_settings) for builder in builder_types]
