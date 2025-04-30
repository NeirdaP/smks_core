from typing import List, Optional

from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.exceptions.limbs.root import MultipleRootsError
from smks_core.src.pymonk.api.services.lazy_assets_loader import LazyAssetsLoader


class AssetsFacade:
    """
    Class that handles multiple Assets within a Maya scene
    """
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._assets_loader = LazyAssetsLoader()  # singleton
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    # region Properties
    @property
    def root_limb_models(self):
        """
        Retrieves root limb models using the LazyRootLimbModelsLoader.
        """
        return self._assets_loader.root_limb_models

    @property
    def root_limb_model(self):
        root_limb_models = self.root_limb_models
        if not root_limb_models:
            return None
        amount = len(root_limb_models)
        if amount > 1:
            raise MultipleRootsError(f'Expected only one root, got: {amount}.')
        root_limb_models = root_limb_models[0]
        return root_limb_models

    @property
    def assets(self):
        """
        Return all the scenes assets, based on existing LimbModels of type
        root.
        Returns:
            list of Asset instances for each root LimbModel in the scene.
        """
        return self._assets_loader.assets

    @property
    def asset(self) -> Optional[Asset]:
        """
        Returns:
            Single MayaAsset instance in the scene if any, or None.
        Raises:
            MultipleRootsError: if more than one asset
        """
        assets = self.assets
        if not assets:
            return None
        amount = len(assets)
        if amount > 1:
            raise MultipleRootsError(f'Expected only one root, got: {amount}.')
        return assets[0]

    @property
    def asset_namespaces(self) -> List[str]:
        """
        Returns:
            List of all asset namespaces.
        """
        _asset_namespaces = [limb_model.namespace()
                             for limb_model in self.root_limb_models]
        return _asset_namespaces
    # endregion
