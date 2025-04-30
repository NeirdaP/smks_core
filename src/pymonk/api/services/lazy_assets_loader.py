from typing import List

from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_tools import (
    get_maya_asset_from_root_limb_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import \
    MayaLimbModel

from smks_core.src.pymonk.api.services.lazy_root_limb_models_loader import \
    LazyRootLimbModelsLoader


class LazyAssetsLoader:
    """
    Class that handles multiple Assets within a Maya scene
    """
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._assets = []
            cls._root_limb_loader = LazyRootLimbModelsLoader()  # singleton
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    @property
    def root_limb_models(self) -> List[MayaLimbModel]:
        """
        Retrieves root limb models using the LazyRootLimbModelsLoader.
        """
        return self._root_limb_loader.root_limb_models

    @property
    def assets(self) -> List[Asset]:
        """
        Return all the scenes assets, based on existing LimbModels of type
        root.
        Returns:
            list of Asset instances for each root LimbModel in the scene.
        """
        root_limb_models = self.root_limb_models

        if not root_limb_models:
            self._assets.clear()
            return self._assets

        self._filter_missing_assets(root_limb_models)
        self._add_not_yet_cached_assets(root_limb_models)

        return self._assets

    # region Private Methods
    def _filter_missing_assets(self, root_limb_models: List[MayaLimbModel]):
        """Remove missing assets"""
        self._assets = [asset for asset in self._assets if
                        asset.root.model in root_limb_models]

    def _add_not_yet_cached_assets(self, root_limb_models):
        stored_limb_models = {asset.root.model for asset in self._assets}

        # Add new assets
        for root_limb_model in root_limb_models:
            if root_limb_model not in stored_limb_models:
                self._assets.append(get_maya_asset_from_root_limb_model(
                        root_limb_model))
    # endregion
