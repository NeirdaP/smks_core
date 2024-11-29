from typing import List

from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.pymonk.assets.maya._maya_asset_structure_manager import (
    _MayaAssetStructureManager)

from smks_core.pymonk.assets.maya.limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)


class _MayaLimbAbstractBuilderManager(MayaLimbModelManager):
    @staticmethod
    def get_builders(builder_names: List, model: MayaLimbModel,
                     limb_settings: LimbSettings) -> List:
        from smks_core.pymonk.assets.maya.limbs.builders.builders_registry_setup import \
            BUILDERS_REGISTRY
        builder_types = BUILDERS_REGISTRY.get_builders(builder_names)
        return [builder(model, limb_settings) for builder in builder_types]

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

    def _get_builder_instances(self, builder_names) -> List:
        return self.get_builders(builder_names, self.model, self.limb_settings)
